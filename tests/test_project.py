"""Behavioral checks for data, model compatibility and dashboard user journeys."""

from datetime import date
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from road_risk import (
    ProjectDataError, category_options, encode_scenarios, filter_records, load_data,
    load_model, predict_scenarios, risk_band, scenario_row,
)
from air_quality import (
    MODEL_FEATURES as AIR_FEATURES, air_quality_band, feature_bounds,
    load_data as load_air_data, load_model as load_air_model, predict_air_quality,
)


def button(app, label):
    return next(b for b in app.button if b.label == label)


class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_data()
        cls.bundle = load_model()
        cls.options = category_options(cls.data)

    def sample(self):
        return scenario_row(date(2025, 4, 15), 18, "urban", 3, 1, "rain", "low", 28, "high", "weather", 2)

    def test_cleaned_data_quality(self):
        self.assertEqual(self.data.shape, (20000, 17))
        self.assertEqual(int(self.data.isna().sum().sum()), 0)
        self.assertEqual(int(self.data.duplicated().sum()), 0)
        self.assertTrue((self.data.day_of_week == self.data.record_date.dt.day_name()).all())

    def test_legacy_bundle_scores_without_metadata(self):
        minimal = {k: self.bundle[k] for k in ("model", "feature_columns")}
        scores = predict_scenarios(minimal, [self.sample()], self.options)
        self.assertTrue(np.isfinite(scores).all())
        self.assertTrue(((0 <= scores) & (scores <= 1)).all())

    def test_single_row_encoding_matches_full_dataset(self):
        d = self.data.copy()
        d["month"], d["day"] = d.record_date.dt.month, d.record_date.dt.day
        raw = d.drop(columns=["date", "record_date", "risk_score", "accident_severity"])
        expected = pd.get_dummies(raw, drop_first=True).reindex(columns=self.bundle["feature_columns"])
        for i in (0, 1, 57, 1000, 19999):
            actual = encode_scenarios([raw.iloc[i].to_dict()], self.bundle["feature_columns"], self.options)
            np.testing.assert_array_equal(actual.astype(float).to_numpy()[0], expected.iloc[i].astype(float).to_numpy())

    def test_all_category_values_keep_the_correct_baseline(self):
        for column, values in self.options.items():
            for value in values:
                with self.subTest(column=column, value=value):
                    row = self.sample(); row[column] = value
                    one = encode_scenarios([row], self.bundle["feature_columns"], self.options)
                    batch = encode_scenarios([row, self.sample()], self.bundle["feature_columns"], self.options)
                    np.testing.assert_array_equal(one.to_numpy()[0], batch.to_numpy()[0])

    def test_invalid_category_and_ranges_are_rejected(self):
        for column, value in [("weather", "snow"), ("lanes", 0), ("hour", 24), ("temperature", float("nan")), ("vehicles_involved", 1.5)]:
            with self.subTest(column=column):
                row = self.sample(); row[column] = value
                with self.assertRaises(ProjectDataError):
                    predict_scenarios(self.bundle, [row], self.options)

    def test_date_flags_and_leap_day(self):
        row = scenario_row(date(2024, 2, 29), 8, "urban", 3, 1, "rain", "low", 28, "high", "weather", 2)
        self.assertEqual((row["day_of_week"], row["is_weekend"], row["is_peak_hour"], row["month"], row["day"]), ("Thursday", 0, 1, 2, 29))
        self.assertEqual(scenario_row(date(2025, 4, 19), 11, "urban", 3, 1, "rain", "low", 28, "high", "weather", 2)["is_weekend"], 1)

    def test_missing_and_malformed_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            for loader in (load_data, load_model):
                with self.assertRaises(ProjectDataError): loader(p / "missing")
            joblib.dump({"wrong": "schema"}, p / "model.joblib")
            with self.assertRaises(ProjectDataError): load_model(p / "model.joblib")
            (p / "data.csv").write_text("wrong\n1\n", encoding="utf-8")
            with self.assertRaises(ProjectDataError): load_data(p / "data.csv")

    def test_filter_counts_and_empty_selection(self):
        actual = filter_records(self.data, ["fog"], ["urban"])
        expected = self.data.loc[(self.data.weather == "fog") & (self.data.road_type == "urban")]
        self.assertEqual(len(actual), len(expected))
        self.assertTrue(filter_records(self.data, start=date(2030, 1, 1)).empty)

    def test_band_boundaries(self):
        self.assertEqual([risk_band(s) for s in [0, .34999, .35, .64999, .65, 1]], ["Low", "Low", "Medium", "Medium", "High", "High"])


class AirQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_air_data()
        cls.bundle = load_air_model()
        cls.bounds = feature_bounds(cls.data)

    def row(self):
        return {column: self.bounds[column][2] for column in AIR_FEATURES}

    def test_cleaned_air_quality_table(self):
        self.assertEqual(self.data.shape[0], 7674)
        self.assertEqual(int(self.data[list(AIR_FEATURES)].isna().sum().sum()), 0)
        self.assertTrue((self.data["CO(GT)"] >= 0).all())

    def test_air_model_scores_within_bounds(self):
        scores = predict_air_quality(self.bundle, [self.row()])
        self.assertTrue(np.isfinite(scores).all())
        self.assertTrue((scores >= 0).all())

    def test_air_band_boundaries(self):
        self.assertEqual(
            [air_quality_band(v) for v in [0, 1.29, 1.3, 2.39, 2.4, 9]],
            ["Low", "Low", "Moderate", "Moderate", "High", "High"],
        )

    def test_invalid_air_input_is_rejected(self):
        row = self.row()
        row["T"] = float("nan")
        with self.assertRaises(ProjectDataError):
            predict_air_quality(self.bundle, [row])

    def test_missing_and_malformed_air_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            with self.assertRaises(ProjectDataError):
                load_air_model(path / "missing")
            joblib.dump({"wrong": "schema"}, path / "air.joblib")
            with self.assertRaises(ProjectDataError):
                load_air_model(path / "air.joblib")


class DashboardTests(unittest.TestCase):
    def start(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=40).run()
        self.assertFalse(app.exception, [e.message for e in app.exception])
        return app

    def test_dashboard_loads_and_filters_reset(self):
        app = self.start()
        self.assertEqual(app.metric[0].value, "20,000")
        app.multiselect(key="filter_weather").set_value(["fog"]).run()
        expected = len(load_data().query("weather == 'fog'"))
        self.assertEqual(app.metric[0].value, f"{expected:,}")
        button(app, "Reset filters").click().run()
        self.assertEqual(app.metric[0].value, "20,000")
        self.assertFalse(app.exception)

    def test_submit_returns_a_score_and_preserves_result(self):
        app = self.start()
        button(app, "Estimate risk index").click().run()
        self.assertFalse(app.exception)
        result = app.session_state["scenario_result"]
        self.assertTrue(0 <= result["score"] <= 1)
        matching = [m for m in app.metric if m.label == "Estimated risk index"]
        self.assertEqual(len(matching), 1)
        self.assertEqual(matching[0].value, f"{result['score']:.3f} / 1.000")
        button(app, "Reset filters").click().run()
        self.assertEqual(app.session_state["scenario_result"], result)

    def test_incomplete_date_range_has_an_empty_state(self):
        app = self.start()
        app.date_input(key="filter_dates").set_value((date(2023, 1, 1),)).run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Select both" in i.value for i in app.info))

    def test_startup_error_has_recovery_instructions(self):
        with patch("road_risk.load_model", side_effect=ProjectDataError("The prediction model is missing. Run code.ipynb, then restart the app.")):
            import streamlit as st
            st.cache_resource.clear()
            app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=40).run()
            self.assertFalse(app.exception)
            self.assertTrue(any("model is missing" in e.value for e in app.error))
        st.cache_resource.clear()

    def test_air_quality_tab_renders_and_scores(self):
        app = self.start()
        self.assertIn("Mean CO(GT)", [m.label for m in app.metric])
        button(app, "Estimate CO reading").click().run()
        self.assertFalse(app.exception)
        result = app.session_state["air_result"]
        self.assertGreaterEqual(result["value"], 0)
        matching = [m for m in app.metric if m.label == "Estimated CO(GT)"]
        self.assertEqual(len(matching), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
