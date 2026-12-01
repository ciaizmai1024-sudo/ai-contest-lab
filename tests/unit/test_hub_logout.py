import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError
from portal.app.services.hub_logout import stop_own_server


class HubLogoutTests(unittest.TestCase):
    @patch('portal.app.services.hub_logout.urllib.request.urlopen')
    def test_requests_only_the_portal_session_users_server_stop(self, urlopen):
        response = MagicMock()
        response.status = 202
        response.__enter__.return_value = response
        urlopen.return_value = response
        ok, reason = stop_own_server('http://jupyterhub:8000/hub/api', 'shared-secret', 'stu_03')
        self.assertTrue(ok)
        self.assertEqual(reason, 'http_202')
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, 'http://jupyterhub:8000/hub/internal/portal-stop-server')
        self.assertEqual(request.get_method(), 'POST')
        self.assertEqual(request.get_header('X-internal-token'), 'shared-secret')
        self.assertEqual(json.loads(request.data), {'username': 'stu_03'})
        self.assertNotIn('admin', request.data.decode())

    @patch('portal.app.services.hub_logout.urllib.request.urlopen')
    def test_missing_identity_or_internal_secret_is_noop(self, urlopen):
        self.assertEqual(stop_own_server('http://hub/hub/api', '', 'stu01'),
                         (False, 'missing_internal_identity'))
        self.assertEqual(stop_own_server('http://hub/hub/api', 'secret', ''),
                         (False, 'missing_internal_identity'))
        urlopen.assert_not_called()

    @patch('portal.app.services.hub_logout.urllib.request.urlopen')
    def test_absent_server_is_idempotent_and_api_failure_is_nonfatal(self, urlopen):
        urlopen.side_effect = HTTPError('url', 404, 'not found', {}, None)
        self.assertEqual(stop_own_server('http://hub/hub/api', 'secret', 'stu01'),
                         (True, 'server_absent'))
        urlopen.side_effect = HTTPError('url', 403, 'forbidden', {}, None)
        self.assertEqual(stop_own_server('http://hub/hub/api', 'secret', 'stu01'),
                         (False, 'http_403'))

if __name__ == '__main__':
    unittest.main()
