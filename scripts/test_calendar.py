import unittest,datetime as dt
from calendar_source import parse,select_calendar
end=dt.date(2026,12,21)
old={(end-dt.timedelta(days=i)).isoformat():0 for i in range(366)}
old['2026-10-21']=3
class CalendarTests(unittest.TestCase):
    def test_public(self):
        page='34 contributions in the last year'+''.join(f'<td data-date="{k}" data-level="{v}"></td>' for k,v in old.items())
        self.assertEqual(parse(page),(old,34))
    def test_new_date(self):
        new=dict(old);new.pop(min(new));new['2026-12-22']=1
        self.assertEqual(select_calendar(old,new,35,'Public')[0],new)
    def test_same_day(self):
        new=dict(old);new['2026-10-21']=4
        self.assertEqual(sum(bool(i) for i in select_calendar(old,new,35,'Public')[0].values()),1)
    def test_invalid(self):
        with self.assertRaises(ValueError):parse('<html>Login</html>')
        with self.assertRaises(ValueError):select_calendar(old,{},0,'API')
    def test_stale(self):
        with self.assertRaises(ValueError):select_calendar({'2026-12-22':1},old,34,'API')
if __name__=='__main__':unittest.main()
