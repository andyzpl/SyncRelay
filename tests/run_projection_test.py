"""Execute new production SELECTs in SQLite; does not execute Objective-C."""
import sqlite3
import unittest
from library_task_test import STORE, statements, schema

class RunProjectionTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        schema(self.db)
    def tearDown(self): self.db.close()
    def test_all_new_projection_queries_parse_against_production_schema(self):
        section = STORE.split('- (NSArray<NSDictionary *> *)activeRunsForAccount:',1)[1].split('- (NSArray<NSString *> *)allocatedTargetsForPlan:',1)[0]
        sqls = [sql for sql in statements(section) if sql.startswith('SELECT ')]
        self.assertGreaterEqual(len(sqls), 8)
        for sql in sqls:
            with self.subTest(sql=sql):
                self.db.execute(sql, ['fixture'] * sql.count('?')).fetchall()
    def test_no_activity_without_real_attempt(self):
        section = STORE.split('- (NSDictionary *)libraryItemSendStats:',1)[1].split('- (NSArray<NSString *> *)allocatedTargetsForPlan:',1)[0]
        sql = next(sql for sql in statements(section) if sql.startswith('SELECT MAX(COALESCE(a.ended_at,a.started_at))'))
        self.assertEqual(self.db.execute(sql, ['item','account']).fetchone(), (None,))
        self.assertNotIn('result[@"lastActivityAt"] = result[@"startedAt"]', section)
if __name__ == '__main__': unittest.main()
