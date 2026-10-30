"""Team202606: schema regression checks, not live model/API tests."""
import copy
import json
from pathlib import Path
import unittest
from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "contracts/prediction-result.schema.json").read_text())
VALIDATOR = Draft202012Validator(SCHEMA)


def fixture(name):
    return json.loads((ROOT / "contracts/examples" / f"{name}.json").read_text())


class PredictionContractTests(unittest.TestCase):
    def test_schema_and_explicit_fixtures(self):
        Draft202012Validator.check_schema(SCHEMA)
        for name in ("recognized", "unknown", "unavailable"):
            with self.subTest(name=name):
                response = fixture(name)
                VALIDATOR.validate(response)
                self.assertIs(response["example_only"], True)

    def test_recognized_requires_candidate_and_model(self):
        for field in ("label", "text", "model_version"):
            with self.subTest(field=field):
                response = fixture("recognized")
                response[field] = None
                with self.assertRaises(ValidationError):
                    VALIDATOR.validate(response)

    def test_unknown_cannot_carry_accepted_word(self):
        for field in ("label", "text"):
            response = fixture("unknown")
            response[field] = "unexpected candidate"
            with self.assertRaises(ValidationError):
                VALIDATOR.validate(response)

    def test_error_cannot_pretend_to_be_prediction(self):
        for field, value in (("label", "HELLO"), ("score", 0.99), ("error", None)):
            with self.subTest(field=field):
                response = fixture("unavailable")
                response[field] = value
                with self.assertRaises(ValidationError):
                    VALIDATOR.validate(response)

    def test_missing_fields_bad_scores_extra_fields(self):
        base = fixture("recognized")
        cases = []
        missing = copy.deepcopy(base)
        del missing["request_id"]
        cases.append(missing)
        for value in (-0.1, 1.1, "0.9"):
            changed = copy.deepcopy(base)
            changed["score"] = value
            cases.append(changed)
        extra = copy.deepcopy(base)
        extra["participant_name"] = "synthetic example"
        cases.append(extra)
        for response in cases:
            with self.subTest(response=response):
                with self.assertRaises(ValidationError):
                    VALIDATOR.validate(response)

    def test_real_marker_allowed_without_relabeling_fixture(self):
        response = fixture("recognized")
        response["example_only"] = False
        VALIDATOR.validate(response)
        self.assertIs(fixture("recognized")["example_only"], True)

    def test_openapi_references_shared_schema(self):
        spec = json.loads((ROOT / "contracts/openapi.json").read_text())
        operation = spec["paths"]["/api/v1/predict"]["post"]
        request = operation["requestBody"]["content"]["multipart/form-data"]["schema"]
        self.assertIn("video", request["required"])
        self.assertEqual(spec["info"]["version"], "0.1.0")
        self.assertEqual(set(operation["responses"]), {"200", "400", "413", "415", "422", "500", "503"})
        for response in operation["responses"].values():
            ref = response["content"]["application/json"]["schema"]["allOf"][0]["$ref"]
            self.assertEqual(ref, "./prediction-result.schema.json")
            self.assertTrue((ROOT / "contracts" / ref).is_file())

    def test_http_status_and_business_result_cannot_disagree(self):
        spec = json.loads((ROOT / "contracts/openapi.json").read_text())
        responses = spec["paths"]["/api/v1/predict"]["post"]["responses"]

        def validator(http):
            parts = responses[http]["content"]["application/json"]["schema"]["allOf"]
            return Draft202012Validator({"allOf": [SCHEMA, *parts[1:]]})

        validator("200").validate(fixture("recognized"))
        validator("200").validate(fixture("unknown"))
        codes = {"400": "INVALID_REQUEST", "413": "FILE_TOO_LARGE",
                 "415": "UNSUPPORTED_MEDIA", "422": "INVALID_VIDEO",
                 "500": "INTERNAL_ERROR", "503": "MODEL_UNAVAILABLE"}
        for http, code in codes.items():
            with self.subTest(http=http):
                error = fixture("unavailable")
                error["error"]["code"] = code
                validator(http).validate(error)
                with self.assertRaises(ValidationError):
                    validator(http).validate(fixture("recognized"))
                with self.assertRaises(ValidationError):
                    validator("200").validate(error)
        with self.assertRaises(ValidationError):
            validator("500").validate(fixture("unavailable"))


if __name__ == "__main__":
    unittest.main()
