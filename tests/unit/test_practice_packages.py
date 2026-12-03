import io
import os
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from shared import practice_packages as store


def archive(name, mode=0):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w') as z:
        entry = zipfile.ZipInfo(name)
        entry.external_attr = mode << 16
        z.writestr(entry, b'example')
    return output


class PracticePackagesTests(unittest.TestCase):
    def test_publish_keeps_nested_paths_and_uses_unique_destination(self):
        with tempfile.TemporaryDirectory() as root, patch.object(store, 'MIN_FREE', 0):
            first = store.publish(root, archive('模块一/data.csv'), 'student', '三模块练习', 'teach')
            second = store.publish(root, archive('.资料/config.txt'), 'worker', '职工练习', 'teach')
            self.assertEqual(first['destination'], '三模块练习')
            self.assertEqual(second['destination'], '职工练习')
            self.assertEqual((Path(root) / second['id'] / 'files/.资料/config.txt').read_bytes(), b'example')
            self.assertEqual((Path(root) / first['id'] / 'files/模块一/data.csv').read_bytes(), b'example')
            self.assertEqual({p['group'] for p in store.packages(root)}, {'student', 'worker'})

    def test_delete_releases_storage_and_reserves_name_after_delivery(self):
        with tempfile.TemporaryDirectory() as root, patch.object(store, 'MIN_FREE', 0):
            row = store.publish(root, archive('a.txt'), 'student', '练习', 'teach')
            with store.active_payload(root, row['id']):
                with self.assertRaises(store.PackageBusy):
                    store.delete(root, row['id'])
            self.assertTrue(store.delete(root, row['id']))
            self.assertFalse(store.delete(root, row['id']))
            self.assertFalse(store.delete(root, '../outside'))
            self.assertEqual(store.packages(root), [])
            self.assertFalse((Path(root) / row['id'] / 'files').exists())
            with store.active_payload(root, row['id']) as payload:
                self.assertIsNone(payload)
            with self.assertRaises(store.PackageError):
                store.publish(root, archive('b.txt'), 'worker', '练习', 'teach')

    def test_legacy_package_keeps_original_destination(self):
        self.assertEqual(store.delivery_destination({'id': 'pack-abc', 'title': '旧练习'}),
                         '教师发布练习包/旧练习_pack-abc')

    def test_rejects_traversal_links_and_uncompressed_limit_without_publication(self):
        with tempfile.TemporaryDirectory() as root, patch.object(store, 'MIN_FREE', 0):
            for name, mode in [('../escape', 0), ('/absolute', 0), ('C:\\x', 0), ('link', stat.S_IFLNK)]:
                with self.subTest(name=name), self.assertRaises(store.PackageError):
                    store.publish(root, archive(name, mode), 'student', '练习', 'teach')
            with patch.object(store, 'MAX_EXPANDED', 1), self.assertRaises(store.PackageError):
                store.publish(root, archive('large.txt'), 'student', '练习', 'teach')
            self.assertEqual(os.listdir(root), [])
