import unittest
import os
from unittest.mock import patch, MagicMock, mock_open, call
from Tools.Common.Download import DownloadFile, FindUrlBaseOffStr

class TestDownload(unittest.TestCase):
    @patch('Tools.Common.Download.requests.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_DownloadFile(self, MockOpen, MockRequestsGet):
        # Mock response from requests.get
        MockResponse = MagicMock()
        MockResponse.headers = {'content-length': '1024'}
        MockResponse.iter_content.return_value = [b'data1', b'data2']
        MockResponse.raise_for_status.return_value = None
        MockResponse.__enter__.return_value = MockResponse
        MockResponse.__exit__.return_value = None
        MockRequestsGet.return_value = MockResponse

        Url = "http://example.com/file.txt"
        DestFilePath = "C:\\path\\to\\file.txt"
        DownloadFile(Url, DestFilePath)

        MockRequestsGet.assert_called_once_with(Url, stream=True, auth=None)
        MockOpen.assert_called_once_with(DestFilePath, "wb")
        # Check that file write was called with both chunks
        handle = MockOpen()
        handle.write.assert_any_call(b'data1')
        handle.write.assert_any_call(b'data2')

    @patch('Tools.Common.Download.requests.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_DownloadFile_with_auth(self, MockOpen, MockRequestsGet):
        # Mock response from requests.get
        MockResponse = MagicMock()
        MockResponse.headers = {'content-length': '512'}
        MockResponse.iter_content.return_value = [b'authdata']
        MockResponse.raise_for_status.return_value = None
        MockResponse.__enter__.return_value = MockResponse
        MockResponse.__exit__.return_value = None
        MockRequestsGet.return_value = MockResponse

        Url = "http://example.com/file.txt"
        DestFilePath = "C:\\path\\to\\file.txt"
        Username = "testuser"
        Password = "testpass"
        
        with patch('Tools.Common.Download.HTTPBasicAuth') as MockAuth:
            DownloadFile(Url, DestFilePath, Username, Password)
            MockAuth.assert_called_once_with(Username, Password)

    @patch('Tools.Common.Download.requests.get')
    @patch('Tools.Common.Download.BeautifulSoup')
    def test_FindUrlBaseOffStr_found(self, MockBeautifulSoup, MockRequestsGet):
        # Mock response from requests.get
        MockResponse = MagicMock()
        MockResponse.text = "<html></html>"
        MockResponse.raise_for_status.return_value = None
        MockRequestsGet.return_value = MockResponse

        # Mock BeautifulSoup and found links
        MockSoup = MagicMock()
        MockBeautifulSoup.return_value = MockSoup
        MockLink = MagicMock()
        MockLink.__getitem__.return_value = "file1.txt"
        MockSoup.find_all.return_value = [MockLink]

        BaseUrl = "http://example.com"
        Str = "file1"
        result = FindUrlBaseOffStr(BaseUrl, Str)
        self.assertEqual(result, os.path.join(BaseUrl, "file1.txt"))

    @patch('Tools.Common.Download.requests.get')
    @patch('Tools.Common.Download.BeautifulSoup')
    def test_FindUrlBaseOffStr_no_links_found_raises_exception(self, MockBeautifulSoup, MockRequestsGet):
        # Mock response from requests.get
        MockResponse = MagicMock()
        MockResponse.text = "<html></html>"
        MockResponse.raise_for_status.return_value = None
        MockRequestsGet.return_value = MockResponse

        # Mock BeautifulSoup and no found links
        MockSoup = MagicMock()
        MockBeautifulSoup.return_value = MockSoup
        MockSoup.find_all.return_value = []

        BaseUrl = "http://example.com"
        Str = "file2"
        
        with self.assertRaises(Exception) as context:
            FindUrlBaseOffStr(BaseUrl, Str)
        
        self.assertIn('No links were found matching the search criteria', str(context.exception))


    @patch('Tools.Common.Download.requests.get')
    @patch('Tools.Common.Download.BeautifulSoup')
    @patch('Tools.Common.Download.Logger')
    def test_FindUrlBaseOffStr_multiple_links_raises_exception(self, MockLogger, MockBeautifulSoup, MockRequestsGet):
        # Mock the HTTP response
        MockResponse = MagicMock()
        MockResponse.text = "<html></html>"
        MockResponse.raise_for_status.return_value = None
        MockRequestsGet.return_value = MockResponse

        # Mock BeautifulSoup to return multiple links
        MockSoup = MagicMock()
        MockBeautifulSoup.return_value = MockSoup
        MockLink1 = MagicMock()
        MockLink1.__getitem__.return_value = "file1.txt"
        MockLink2 = MagicMock()
        MockLink2.__getitem__.return_value = "file2.txt"
        MockSoup.find_all.return_value = [MockLink1, MockLink2]

        BaseUrl = "http://example.com"
        Str = "file"
        
        with self.assertRaises(Exception) as context:
            FindUrlBaseOffStr(BaseUrl, Str)
        
        # Should print 'Multiple links found' and both links
        MockLogger.error.assert_any_call("Multiple links were found matching the search criteria: file")
        MockLogger.error.assert_any_call(MockLink1)
        MockLogger.error.assert_any_call(MockLink2)
        
        # Should raise exception since multiple links found
        self.assertIn('Multiple links were found matching the search criteria', str(context.exception))
            
    def test_FindUrlBaseOffStr_none_string_returns_baseurl(self):
        BaseUrl = "http://example.com"
        result = FindUrlBaseOffStr(BaseUrl, None)
        self.assertEqual(result, BaseUrl)

    @patch('Tools.Common.Download.requests.get')
    def test_FindUrlBaseOffStr_with_auth(self, MockRequestsGet):
        MockResponse = MagicMock()
        MockResponse.text = "<html></html>"
        MockResponse.raise_for_status.return_value = None
        MockRequestsGet.return_value = MockResponse

        with patch('Tools.Common.Download.HTTPBasicAuth') as MockAuth:
            with patch('Tools.Common.Download.BeautifulSoup') as MockBeautifulSoup:
                MockSoup = MagicMock()
                MockBeautifulSoup.return_value = MockSoup
                MockSoup.find_all.return_value = []
                
                BaseUrl = "http://example.com"
                Username = "testuser"
                Password = "testpass"
                
                try:
                    FindUrlBaseOffStr(BaseUrl, "test", Username, Password)
                except Exception:
                    pass  # Expected exception for no links found
                
                MockAuth.assert_called_once_with(Username, Password)

if __name__ == '__main__': # pragma: no cover
    unittest.main()