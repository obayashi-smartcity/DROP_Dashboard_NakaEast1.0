import csv
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from prepare_nakanoshima_data import prepare_data, read_ignore_config


USER_COLUMNS = [
    "account_id",
    "account_name",
    "created_at",
    "inflow_event_id",
    "gender",
    "age_group",
    "del_flg",
    "is_operation_member",
]
DROP_COLUMNS = [
    "artwork_id",
    "tenant",
    "post_collab_event_name",
    "post_dated_at",
    "sentence",
    "account_id",
    "account_name",
    "open_range",
    "image_file_path",
    "image_file_path_thumbnail",
    "latitude",
    "longitude",
]


class PrepareNakanoshimaDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.directory = Path(self.temporary_directory.name)
        self.users_csv = self.directory / "mart_user.csv"
        self.drops_csv = self.directory / "mart_drop.csv"

    def write_csv(self, path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
        with path.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)

    def test_ignore_config_reads_account_and_artwork_ids(self) -> None:
        ignore_file = self.directory / "ignore.json"
        ignore_file.write_text(
            json.dumps(
                {
                    "ignored_account_ids": [" account-id "],
                    "ignore_artwork_ids": [" artwork-id "],
                }
            ),
            encoding="utf-8",
        )

        self.assertEqual(
            read_ignore_config(ignore_file), ({"account-id"}, {"artwork-id"})
        )

    def build_data(self) -> dict:
        self.write_csv(
            self.users_csv,
            USER_COLUMNS,
            [
                {
                    "account_id": "before",
                    "account_name": "Before",
                    "created_at": "2026-10-16 23:59:59",
                    "inflow_event_id": "nakanoshima",
                    "gender": "男性",
                    "age_group": "40代",
                    "del_flg": "False",
                    "is_operation_member": "False",
                },
                {
                    "account_id": "duplicate",
                    "account_name": "First Nick",
                    "created_at": "2026-10-17 00:00:00",
                    "inflow_event_id": "nakanoshima",
                    "gender": "女性",
                    "age_group": "30代",
                    "del_flg": "True",
                    "is_operation_member": "False",
                },
                {
                    "account_id": "duplicate",
                    "account_name": "Later Nick",
                    "created_at": "2026-10-18 12:00:00",
                    "inflow_event_id": "nakanoshima",
                    "gender": "女性",
                    "age_group": "30代",
                    "del_flg": "True",
                    "is_operation_member": "False",
                },
                {
                    "account_id": "operation-member",
                    "account_name": "Operation Member",
                    "created_at": "2026-11-01 12:00:00",
                    "inflow_event_id": "nakanoshima",
                    "gender": "男性",
                    "age_group": "40代",
                    "del_flg": "False",
                    "is_operation_member": " TRUE ",
                },
                {
                    "account_id": "other-event",
                    "account_name": "Other",
                    "created_at": "2026-10-17 08:00:00",
                    "inflow_event_id": "another-event",
                    "gender": "無回答",
                    "age_group": "",
                    "del_flg": "False",
                    "is_operation_member": "False",
                },
            ],
        )
        self.write_csv(
            self.drops_csv,
            DROP_COLUMNS,
            [
                {
                    "artwork_id": "linked",
                    "tenant": "nakanoshima",
                    "post_collab_event_name": "nakanoshima",
                    "post_dated_at": "2026-10-17 09:00:00",
                    "sentence": "<script>alert(1)</script>",
                    "account_id": "duplicate",
                    "account_name": "Post Nickname",
                    "open_range": "001",
                    "image_file_path": "https://private.invalid/image.jpg",
                    "image_file_path_thumbnail": "https://private.invalid/image_thumbnail.jpg",
                    "latitude": "34.7",
                    "longitude": "135.5",
                },
                {
                    "artwork_id": "post-without-registration",
                    "tenant": "nakanoshima",
                    "post_collab_event_name": "nakanoshima",
                    "post_dated_at": "2026-10-18 09:00:00",
                    "sentence": "Include post without registration",
                    "account_id": "unknown",
                    "account_name": "Unknown Author",
                    "open_range": "001",
                    "image_file_path": "",
                    "image_file_path_thumbnail": "",
                    "latitude": "",
                    "longitude": "",
                },
                {
                    "artwork_id": "operation-member-post",
                    "tenant": "nakanoshima",
                    "post_collab_event_name": "nakanoshima",
                    "post_dated_at": "2026-11-02 09:00:00",
                    "sentence": "Include operation-member post",
                    "account_id": "operation-member",
                    "account_name": "Operation Member",
                    "open_range": "001",
                    "image_file_path": "https://private.invalid/operation-member.jpg",
                    "image_file_path_thumbnail": "",
                    "latitude": "34.7",
                    "longitude": "135.5",
                },
                {
                    "artwork_id": "private-post",
                    "tenant": "nakanoshima",
                    "post_collab_event_name": "nakanoshima",
                    "post_dated_at": "2026-11-03 09:00:00",
                    "sentence": "Do not include private post",
                    "account_id": "duplicate",
                    "open_range": "002",
                    "image_file_path": "https://private.invalid/private.jpg",
                    "image_file_path_thumbnail": "",
                    "latitude": "34.7",
                    "longitude": "135.5",
                },
                {
                    "artwork_id": "private-post-numeric",
                    "tenant": "nakanoshima",
                    "post_collab_event_name": "nakanoshima",
                    "post_dated_at": "2026-11-04 09:00:00",
                    "sentence": "Do not include numeric private post",
                    "account_id": "duplicate",
                    "open_range": "2",
                    "image_file_path": "https://private.invalid/private-numeric.jpg",
                    "image_file_path_thumbnail": "",
                    "latitude": "34.7",
                    "longitude": "135.5",
                },
                {
                    "artwork_id": "other-event-post",
                    "tenant": "elsewhere",
                    "post_collab_event_name": "another-event",
                    "post_dated_at": "2026-10-18 09:00:00",
                    "sentence": "Do not include",
                    "account_id": "duplicate",
                    "open_range": "001",
                    "image_file_path": "",
                    "image_file_path_thumbnail": "",
                    "latitude": "",
                    "longitude": "",
                },
            ],
        )
        return prepare_data(
            self.users_csv,
            self.drops_csv,
            generated_at=datetime(2026, 11, 2, tzinfo=timezone.utc),
        )

    def test_boundary_deduplication_and_post_filters(self) -> None:
        payload = self.build_data()

        self.assertEqual(payload["summary"], {"registration_count": 1, "drop_count": 3})
        self.assertEqual(payload["users"][0]["account_id"], "duplicate")
        self.assertEqual(payload["users"][0]["nickname"], "First Nick")
        self.assertEqual(payload["users"][0]["gender"], "女性")
        self.assertEqual(payload["users"][0]["age_group"], "30代")
        self.assertEqual(payload["registrations"][0]["date"], "2026-10-17")
        self.assertEqual(payload["registrations"][0]["nicknames"], ["First Nick"])
        self.assertEqual(payload["drops"][0]["nickname"], "First Nick")
        self.assertEqual(payload["drops"][0]["latitude"], 34.7)
        self.assertEqual(payload["drops"][0]["longitude"], 135.5)
        self.assertEqual(payload["drops"][0]["image_file_path"], "https://private.invalid/image.jpg")
        self.assertEqual(payload["drops"][0]["image_file_path_thumbnail"], "https://private.invalid/image_thumbnail.jpg")
        self.assertEqual(payload["meta"]["latest_timestamp"], "2026-11-02 09:00:00")
        self.assertEqual(payload["meta"]["period"]["end"], "2026-11-02")
        self.assertEqual(
            [drop["account_id"] for drop in payload["drops"]],
            ["duplicate", "unknown", "operation-member"],
        )
        self.assertEqual(payload["drops"][1]["nickname"], "Unknown Author")
        self.assertEqual(payload["drops"][2]["nickname"], "Operation Member")
        self.assertIn("Include post without registration", json.dumps(payload))
        self.assertNotIn("operation-member", [user["account_id"] for user in payload["users"]])
        self.assertIn("Include operation-member post", json.dumps(payload))
        self.assertNotIn("private-post", json.dumps(payload))
        self.assertNotIn("private post", json.dumps(payload))

    def test_numeric_public_open_range_is_included(self) -> None:
        self.build_data()
        with self.drops_csv.open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        rows[0]["open_range"] = "1"
        self.write_csv(self.drops_csv, DROP_COLUMNS, rows)

        payload = prepare_data(self.users_csv, self.drops_csv)

        self.assertEqual(payload["summary"]["drop_count"], 3)
        self.assertEqual(payload["drops"][0]["account_id"], "duplicate")

    def test_post_is_included_when_author_registered_through_another_event(self) -> None:
        self.build_data()
        with self.drops_csv.open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        rows.append(
            {
                "artwork_id": "other-event-author-post",
                "tenant": "nakanoshima",
                "post_collab_event_name": "nakanoshima",
                "post_dated_at": "2026-11-05 09:00:00",
                "sentence": "Nakanoshima post by a different-event registrant",
                "account_id": "other-event",
                "account_name": "Other Event Author",
                "open_range": "001",
                "image_file_path": "",
                "image_file_path_thumbnail": "",
                "latitude": "34.7",
                "longitude": "135.5",
            }
        )
        self.write_csv(self.drops_csv, DROP_COLUMNS, rows)

        payload = prepare_data(self.users_csv, self.drops_csv)

        self.assertEqual(payload["summary"], {"registration_count": 1, "drop_count": 4})
        self.assertEqual(payload["users"][0]["account_id"], "duplicate")
        included_post = next(
            drop for drop in payload["drops"] if drop["account_id"] == "other-event"
        )
        self.assertEqual(included_post["nickname"], "Other Event Author")
        self.assertEqual(
            included_post["sentence"], "Nakanoshima post by a different-event registrant"
        )

    def test_posts_are_generated_without_nakanoshima_registrations(self) -> None:
        self.build_data()
        with self.users_csv.open(encoding="utf-8", newline="") as source:
            users = list(csv.DictReader(source))
        for user in users:
            if user["account_id"] == "duplicate":
                user["inflow_event_id"] = "another-event"
        self.write_csv(self.users_csv, USER_COLUMNS, users)

        payload = prepare_data(self.users_csv, self.drops_csv)

        self.assertEqual(payload["summary"], {"registration_count": 0, "drop_count": 3})
        self.assertEqual(payload["users"], [])
        post = next(drop for drop in payload["drops"] if drop["account_id"] == "duplicate")
        self.assertEqual(post["nickname"], "Post Nickname")

    def test_ignored_account_is_excluded_only_from_registrations(self) -> None:
        self.build_data()
        with self.users_csv.open(encoding="utf-8", newline="") as source:
            users = list(csv.DictReader(source))
        users.append(
            {
                "account_id": "visible",
                "account_name": "Visible User",
                "created_at": "2026-11-01 12:00:00",
                "inflow_event_id": "nakanoshima",
                "gender": "男性",
                "age_group": "40代",
                "del_flg": "False",
                "is_operation_member": "False",
            }
        )
        self.write_csv(self.users_csv, USER_COLUMNS, users)

        with self.drops_csv.open(encoding="utf-8", newline="") as source:
            drops = list(csv.DictReader(source))
        drops.append(
            {
                "artwork_id": "visible-post",
                "tenant": "nakanoshima",
                "post_collab_event_name": "nakanoshima",
                "post_dated_at": "2026-11-05 09:00:00",
                "sentence": "Visible post",
                "account_id": "visible",
                "open_range": "001",
                "image_file_path": "",
                "image_file_path_thumbnail": "",
                "latitude": "34.7",
                "longitude": "135.5",
            }
        )
        self.write_csv(self.drops_csv, DROP_COLUMNS, drops)

        payload = prepare_data(
            self.users_csv,
            self.drops_csv,
            ignored_account_ids={" duplicate "},
        )

        self.assertEqual(payload["summary"], {"registration_count": 1, "drop_count": 4})
        self.assertEqual([user["account_id"] for user in payload["users"]], ["visible"])
        self.assertEqual(
            [drop["account_id"] for drop in payload["drops"]],
            ["duplicate", "unknown", "operation-member", "visible"],
        )
        self.assertEqual(payload["registrations"][0]["nicknames"], ["Visible User"])
        self.assertIn("duplicate", [drop["account_id"] for drop in payload["drops"]])
        self.assertNotIn("First Nick", json.dumps(payload))

    def test_ignored_artwork_id_excludes_only_that_post(self) -> None:
        self.build_data()

        payload = prepare_data(
            self.users_csv,
            self.drops_csv,
            ignored_artwork_ids={" operation-member-post "},
        )

        self.assertEqual(payload["summary"], {"registration_count": 1, "drop_count": 2})
        self.assertEqual(
            [drop["account_id"] for drop in payload["drops"]], ["duplicate", "unknown"]
        )
        self.assertNotIn("Include operation-member post", json.dumps(payload))

    def test_public_payload_includes_approved_attributes_images_and_coordinates(self) -> None:
        serialized = json.dumps(self.build_data())

        self.assertIn('"account_id": "duplicate"', serialized)
        self.assertIn('"latitude": 34.7', serialized)
        self.assertIn('"longitude": 135.5', serialized)
        self.assertIn('"image_file_path": "https://private.invalid/image.jpg"', serialized)
        self.assertNotIn('"latitude"', json.dumps(self.build_data()["users"]))

    def test_tenant_mismatch_stops_generation(self) -> None:
        self.build_data()
        with self.drops_csv.open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        rows[0]["tenant"] = "different-tenant"
        self.write_csv(self.drops_csv, DROP_COLUMNS, rows)

        with self.assertRaisesRegex(ValueError, "tenant mismatch"):
            prepare_data(self.users_csv, self.drops_csv)


if __name__ == "__main__":
    unittest.main()