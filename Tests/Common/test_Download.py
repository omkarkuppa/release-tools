import unittest
import os
from unittest.mock import patch, MagicMock, mock_open, call
from Tools.Common.Download import DownloadFile, FindUrlBaseOffStr

class TestDownload(unittest.TestCase):
    @patch('Tools.Common.Download.urlopen')
    @patch('builtins.open', new_callable=mock_open)
    def test_DownloadFile(self, MockOpen, MockUrlopen):
        # Mock response from urlopen
        MockResponse = MagicMock()
        MockResponse.info.return_value = {"Content-length": "1024"}
        # Simulate reading in two chunks then EOF
        MockResponse.read.side_effect = [b'data1', b'data2', b'']
        MockUrlopen.return_value = MockResponse

        Url = "http://example.com/file.txt"
        DestFilePath = "C:\\path\\to\\file.txt"
        DownloadFile(Url, DestFilePath)

        MockUrlopen.assert_called_once_with(Url)
        MockOpen.assert_called_once_with(DestFilePath, "wb")
        # Check that file write was called with both chunks
        handle = MockOpen()
        handle.write.assert_any_call(b'data1')
        handle.write.assert_any_call(b'data2')

    @patch('Tools.Common.Download.urlopen')
    @patch('Tools.Common.Download.BeautifulSoup')
    def test_FindUrlBaseOffStr_found(self, MockBeautifulSoup, MockUrlopen):
        # Mock response from urlopen
        MockResponse = MagicMock()
        MockResponse.read.return_value = b"<html></html>"
        MockUrlopen.return_value = MockResponse

        # Mock BeautifulSoup and found links
        MockSoup = MagicMock()
        MockBeautifulSoup.return_value = MockSoup
        MockLink = MagicMock()
        MockLink.__getitem__.return_value = "file1.txt"
        MockSoup.findAll.return_value = [MockLink]

        BaseUrl = "http://example.com"
        Str = "file1"
        result = FindUrlBaseOffStr(BaseUrl, Str)
        self.assertEqual(result, os.path.join(BaseUrl, "file1.txt"))

    @patch('Tools.Common.Download.urlopen')
    @patch('Tools.Common.Download.BeautifulSoup')
    def test_FindUrlBaseOffStr_none(self, MockBeautifulSoup, MockUrlopen):
        # Mock response from urlopen
        MockResponse = MagicMock()
        MockResponse.read.return_value = b"<html></html>"
        MockUrlopen.return_value = MockResponse

        # Mock BeautifulSoup and no found links
        MockSoup = MagicMock()
        MockBeautifulSoup.return_value = MockSoup
        MockSoup.findAll.return_value = []

        BaseUrl = "http://example.com"
        Str = "file2"
        result = FindUrlBaseOffStr(BaseUrl, Str)
        self.assertIsNone(result)

    @patch('Tools.Common.Download.urlopen')
    @patch('Tools.Common.Download.BeautifulSoup')
    def test_multiple_links_found(self, MockBeautifulSoup, MockUrlopen):
        # Mock the HTTP response
        MockResponse = MagicMock()
        MockResponse.read.return_value = b"<html></html>"
        MockUrlopen.return_value = MockResponse

        # Mock BeautifulSoup to return multiple links
        MockSoup = MagicMock()
        MockBeautifulSoup.return_value = MockSoup
        MockLink1 = MagicMock()
        MockLink1.__getitem__.return_value = "file1.txt"
        MockLink2 = MagicMock()
        MockLink2.__getitem__.return_value = "file2.txt"
        MockSoup.findAll.return_value = [MockLink1, MockLink2]

        BaseUrl = "http://example.com"
        Str = "file"
        with patch('builtins.print') as mock_print:
            result = FindUrlBaseOffStr(BaseUrl, Str)
            # Should print 'Multiple links found' and both links
            mock_print.assert_any_call('Multiple links found')
            mock_print.assert_any_call(MockLink1)
            mock_print.assert_any_call(MockLink2)
            # Should return None since multiple links found
            self.assertIsNone(result)

if __name__ == '__main__': # pragma: no cover
    unittest.main()