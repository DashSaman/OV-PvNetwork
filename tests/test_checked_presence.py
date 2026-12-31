import time
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

from tests.test_online_user_truth import live_presence as lp
from backend.operations import server_info
from backend.routers import setting


class CheckedPresenceTests(IsolatedAsyncioTestCase):
    def setUp(self):
        lp._presence_cache.clear()
        lp._direct_cache.clear()
        self.spec = dict(id=5, name="Lab", key="demo", address="node.invalid", port=9090,
                         tunnel_address="node.invalid", protocol="udp", ovpn_port=1194)

    def tearDown(self):
        lp._presence_cache.clear()
        lp._direct_cache.clear()

    async def sample(self, central, mock, users=None):
        with patch.object(lp, "_db_snapshot", return_value=(
            users or [("a", "alpha"), ("b", "beta")], central, [self.spec]
        )), patch.object(lp, "NodeRequests", return_value=mock):
            return await lp.get_display_live_presence()

    def node(self, online=0):
        from unittest.mock import Mock
        client = Mock()
        client.transport.ca = "verified-ca.pem"
        client.get_node_info.return_value = {"agent": "pvnetwork-node", "online_count": online}
        client.get_users_usage.return_value = {"users": {"alpha-Lab": 8192, "beta-Lab": 42}}
        client.router_openvpn_status.return_value = {"ok": True, "data": {"enabled": False, "online_common_names": []}}
        return client

    async def test_native_ledger_is_not_a_session_list(self):
        client = self.node()
        data = await self.sample({}, client)
        self.assertEqual(data["online_users"], 0)
        self.assertEqual(data["managed_online_by_node"], {5: 0})
        client.get_users_usage.assert_not_called()

    async def test_native_current_empty_clears_display_only_and_keeps_other_protocol(self):
        central = {5: {"a": (1, 0), "b": (0, 1)}}
        data = await self.sample(central, self.node())
        self.assertEqual(data["counts_by_uuid"], {"b": 1})
        self.assertEqual(central[5]["a"], (1, 0))

    async def test_native_session_count_and_unknown_identity(self):
        data = await self.sample({5: {"a": (2, 0)}}, self.node(2))
        self.assertEqual(data["online_users"], 1)
        self.assertEqual(data["counts_by_uuid"], {"a": 2})
        self.assertEqual(data["partial_node_ids"], [5])
        self.assertEqual(data["managed_online_by_node"], {5: 1})

    async def test_failed_poll_does_not_resurrect_stale_client(self):
        lp._direct_cache[5] = {"at": time.monotonic() - 7, "name": "Lab", "clients": {"alpha-Lab"}}
        client = self.node()
        client.get_node_info.return_value = {}
        data = await self.sample({}, client)
        self.assertEqual(data["counts_by_uuid"], {})
        self.assertEqual(data["failed_node_ids"], [5])
        self.assertEqual(data["partial_node_ids"], [5])

    async def test_one_person_two_nodes_plus_two_sessions_is_three_not_two(self):
        data = lp.merge_presence_snapshot(users=[("a", "alpha")],
            central_counts={1: {"a": (2, 0)}}, node_clients={1: ("Lab", {"alpha-Lab"}), 2: ("West", {"alpha-West"})})
        self.assertEqual(data["counts_by_uuid"], {"a": 3})
        self.assertEqual(data["online_users"], 1)
        self.assertEqual(data["managed_online_by_node"], {1: 1, 2: 1})

    async def test_owner_scoped_node_counts_cannot_inherit_global_values(self):
        data = lp.merge_presence_snapshot(users=[("a", "alpha"), ("b", "beta")],
            central_counts={1: {"a": (1, 0), "b": (2, 0)}}, node_clients={2: ("West", {"beta-West"})})
        with patch("backend.db.engine.sessionLocal"), patch.object(lp, "visible_user_ids", return_value={"a"}):
            filtered = setting._visible_dashboard_payload({"presence": data, "nodes": []},
                {"type": "admin", "username": "demo"})["presence"]
        self.assertEqual(filtered["managed_online_by_node"], {1: 1, 2: 0})
        self.assertEqual(filtered["counts_by_uuid"], {"a": 1})
        self.assertNotIn("_members_by_node", filtered)
        self.assertNotIn("_members_by_node", setting._visible_dashboard_payload(
            {"presence": data}, {"type": "main_admin"})["presence"])

    async def test_legacy_identified_clients_replace_missing_sessions_only_on_their_own_node(self):
        client = self.node()
        client.transport.ca = None
        client.get_users_usage.return_value = {"users": {"alpha-Lab": 81}}
        data = await self.sample({5: {"b": (1, 1)}, 6: {"b": (2, 0)}}, client)
        self.assertEqual(data["counts_by_uuid"], {"a": 1, "b": 3})
        self.assertEqual(lp.scoped_node_totals(data, {"b"}), {5: (1, 1), 6: (1, 2)})
        self.assertEqual(lp.scoped_node_totals(data), {5: (2, 2), 6: (1, 2)})

    async def test_same_id_and_name_on_a_new_endpoint_is_polled_again(self):
        lp._direct_cache[5] = {"at": time.monotonic(), "name": "Lab",
                               "endpoint": ("former.invalid", 9090), "clients": {"alpha-Lab"}}
        client = self.node()
        data = await self.sample({}, client)
        client.get_node_info.assert_called_once()
        self.assertEqual(data["online_users"], 0)

    async def test_bad_tls_binding_does_not_hide_healthy_sibling(self):
        from unittest.mock import AsyncMock
        specs = [dict(self.spec, enabled=True), dict(self.spec, id=6, address="other.invalid", enabled=True)]
        def connect(**kwargs):
            if kwargs["address"] == "other.invalid":
                raise ValueError("Invalid binding")
            return self.node()
        with patch.object(setting, "_dashboard_nodes", return_value=specs), patch.object(
            lp, "get_display_live_presence", AsyncMock(return_value={})
        ), patch("backend.node.requests.NodeRequests", side_effect=connect), patch.dict(
            setting._dashboard_rate_state, {}, clear=True
        ):
            data = await setting._collect_dashboard()
        self.assertEqual([(n["id"], n["available"]) for n in data["nodes"]], [(5, True), (6, False)])

    async def test_public_health_and_live_data_dont_leak_other_accounts_or_sessions(self):
        from backend.routers import node
        from unittest.mock import AsyncMock
        data = lp.merge_presence_snapshot(users=[("a", "alpha"), ("b", "beta")],
            central_counts={5: {"a": (1, 0), "b": (2, 0)}}, node_clients={})
        raw = [{"id": 5, "name": "Lab", "central_online_users": 2, "central_active_sessions": 3,
                "online_count": 2, "online_sessions": 3}]
        user = {"type": "admin", "username": "demo"}
        with patch.object(node, "get_display_live_presence", AsyncMock(return_value=data)), patch.object(
            node, "build_nodes_health", AsyncMock(return_value=raw)
        ), patch.object(node, "visible_user_ids", return_value={"a"}):
            filtered = (await node.public_nodes_health(db=None, user=user)).data[0]
            self.assertEqual((filtered["online_users"], filtered["active_sessions"]), (1, 1))
        with patch("backend.db.engine.sessionLocal"), patch.object(lp, "visible_user_ids", return_value={"a"}):
            view = setting._visible_dashboard_payload({"presence": data, "nodes": raw}, user)
            self.assertEqual(view["nodes"][0]["online_sessions"], 1)
            self.assertNotIn("_sessions_by_node", view["presence"])
            self.assertEqual(raw[0]["online_sessions"], 3)

    async def test_rates_use_client_direction_without_recovered_node_spike(self):
        from collections import deque
        from unittest.mock import AsyncMock
        from backend.operations import user_live_rates as rates
        key = (5, "alpha")
        old = {"total": {key: 10}, "rx": {key: 5}, "tx": {key: 5}}
        new = {"total": {key: 410, (6, "alpha"): 8000000}, "rx": {key: 105}, "tx": {key: 305}}
        with patch.dict(rates._cache, {}, clear=True), patch.object(
            rates, "_samples", deque([(time.monotonic() - 11, old)])
        ), patch.object(rates, "_sample_all", AsyncMock(return_value=new)), patch.object(
            rates, "_uuid_map", return_value={"alpha": "a"}
        ):
            result = (await rates.get_user_live_rates())["rates_bps_by_uuid"]["a"]
        self.assertAlmostEqual(result["down"], 3 * result["up"], delta=0.3)
        self.assertLess(result["total"], 300)

    async def test_swap_reads_enabled_disabled_and_unknown(self):
        for swap, expected in [(SimpleNamespace(total=4096, used=1024, percent=25), (4096, 1024, 25)),
                               (SimpleNamespace(total=0, used=0, percent=0), (0, 0, None)),
                               (OSError("unavailable"), (None, None, None))]:
            with patch.object(server_info.psutil, "swap_memory", side_effect=[swap]):
                out = await server_info.get_server_info()
                self.assertEqual((out.swap_total, out.swap_used, out.swap_percent), expected)
                self.assertGreater(out.memory_total, 0)
