"""Execute new production projection SQL; not Objective-C execution evidence."""
import re
import sqlite3
import unittest
from library_task_test import STORE, schema

def queries(body):
    outcome=re.search(r'#define SRDeliveryOutcomeSQL "([^"\n]+)"',STORE).group(1)
    for expression in re.findall(r'\[self query:(.*?) values:',body,re.S):
        expression=expression.replace('SRDeliveryOutcomeSQL','"'+outcome+'"')
        sql=''.join(re.findall(r'@?"([^"\n]*)"',expression))
        if sql.startswith('SELECT '): yield sql
class AdaptiveProjectionSQLTests(unittest.TestCase):
    def test_outcome_macro_is_defined_until_after_stats(self):
        self.assertGreater(STORE.index("#undef SRDeliveryOutcomeSQL"), STORE.index("- (NSDictionary *)libraryItemSendStats:"))
    def test_queries_execute_in_current_schema(self):
        db=sqlite3.connect(':memory:');schema(db)
        methods=(('- (NSArray<NSDictionary *> *)activeRunsForAccount:', '- (NSArray *)historyForRule:'),('- (NSDictionary *)libraryItemSendStats:', '- (NSArray<NSDictionary *> *)libraryTasksForItem:'))
        total=0
        for start,end in methods:
            body=STORE.split(start,1)[1].split(end,1)[0]
            for sql in queries(body):
                with self.subTest(sql=sql): db.execute(sql,['fixture']*sql.count('?')).fetchall()
                total+=1
        self.assertGreaterEqual(total,4);db.close()
if __name__=='__main__': unittest.main()
