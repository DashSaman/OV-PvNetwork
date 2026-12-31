from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SplitRatesTests(unittest.TestCase):
    """PVN-1017 — separate per-user download/upload + node sparklines."""

    def test_rates_module_computes_split_axes(self):
        source = (ROOT / 'backend' / 'operations' / 'user_live_rates.py').read_text(encoding='utf-8')
        self.assertIn('users_rx', source)
        self.assertIn('users_tx', source)
        self.assertIn('"down": round(down * 8, 1)', source)
        self.assertIn('"up": round(up * 8, 1)', source)
        # Combined stays authoritative for legacy nodes.
        self.assertIn('users = payload.get("users")', source)

    def test_user_table_shows_separate_arrows(self):
        table = (ROOT / 'frontend' / 'src' / 'components' / 'UserTable.jsx').read_text(encoding='utf-8')
        self.assertIn('↓ {fmt(r.down)}', table)
        self.assertIn('↑ {fmt(r.up)}', table)
        self.assertIn('pv-speed-cell', table)
        self.assertIn("pv-speed-down", table)
        self.assertIn("pv-speed-up", table)

    def test_node_sparkline_exists_and_is_lazy(self):
        spark = (ROOT / 'frontend' / 'src' / 'components' / 'NodeSparkline.jsx').read_text(encoding='utf-8')
        page = (ROOT / 'frontend' / 'src' / 'pages' / 'ServerStats.jsx').read_text(encoding='utf-8')
        self.assertIn('<svg', spark)
        self.assertIn('plot.down.line', spark)
        self.assertIn('plot.up.line', spark)
        self.assertIn("lazy(() => import('../components/NodeSparkline')", page)
        self.assertIn('nodeHistoryRef', page)

    def test_renewal_permission_modal_is_weekly(self):
        tpl = (ROOT / 'frontend' / 'templates' / 'subscription.html').read_text(encoding='utf-8')
        self.assertIn('weekKey', tpl)
        self.assertIn('modalDismissKey) === weekKey()', tpl)


class ChartUnitsAndDigestTests(unittest.TestCase):
    """PVN-1018 — chart byte-to-bit fix and daily renewal digest."""

    def test_charts_convert_bytes_to_bits(self):
        chart = (ROOT / 'frontend' / 'src' / 'components' / 'LiveAreaChart.jsx').read_text(encoding='utf-8')
        spark = (ROOT / 'frontend' / 'src' / 'components' / 'NodeSparkline.jsx').read_text(encoding='utf-8')
        series = (ROOT / 'frontend/src/utils/trafficSeries.mjs').read_text(encoding='utf-8')
        for component in (chart, spark):
            self.assertIn('series(history,', component)
            self.assertIn('trafficSeries.mjs', component)
        self.assertIn('Number(bytes) || 0) * 8', series)
        self.assertIn('rate(point.down)', chart)
        self.assertIn('rate(point.up)', chart)

    def test_renewal_alerts_are_daily_digest(self):
        source = (ROOT / 'backend' / 'operations' / 'telegram_monitor.py').read_text(encoding='utf-8')
        self.assertIn('renewal_digest_at', source)
        self.assertIn('>= 86400', source)
        self.assertIn('خلاصه ۲۴ ساعته', source)
        # The per-tick burst sender must be gone.
        self.assertNotIn('for message in build_renewal_transition_messages(old, renewal):', source)


if __name__ == '__main__':
    unittest.main()
