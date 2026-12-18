# -*- coding: utf-8 -*-
#
# Please refer to AUTHORS.rst for a complete list of Copyright holders.
# Copyright (C) 2022-2026, Agoras Developers.

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from agoras.core.sheet import ScheduleSheet, Sheet, SheetRow

# SheetRow Tests


def test_sheetrow_instantiation():
    """Test SheetRow can be instantiated."""
    row = SheetRow(['val1', 'val2', 'val3'], ['col1', 'col2', 'col3'])
    assert row.data == ['val1', 'val2', 'val3']
    assert row.headers == ['col1', 'col2', 'col3']


# Sheet Class Tests

def test_sheet_instantiation():
    """Test Sheet can be instantiated."""
    sheet = Sheet(
        sheet_id='test_id',
        client_email='test@example.com',
        private_key='test_key'
    )
    assert sheet is not None
    assert sheet.sheet_id == 'test_id'
    assert sheet._authenticated is False


def test_sheet_has_required_methods():
    """Test Sheet has required methods."""
    assert hasattr(Sheet, 'authenticate')
    assert hasattr(Sheet, 'get_worksheet')


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_authenticate(mock_creds, mock_authorize):
    """Test Sheet authentication."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'private-key')
    result = await sheet.authenticate()

    assert sheet._authenticated is True
    assert sheet._client is mock_client
    assert sheet._spreadsheet is mock_spreadsheet
    assert result is sheet


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_authenticate_caching(mock_creds, mock_authorize):
    """Test Sheet authentication caching."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key')

    await sheet.authenticate()
    first_call_count = mock_authorize.call_count

    await sheet.authenticate()

    # Should not call authorize again
    assert mock_authorize.call_count == first_call_count


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_get_worksheet_by_name(mock_creds, mock_authorize):
    """Test Sheet get_worksheet by name."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_worksheet = MagicMock()
    mock_spreadsheet.worksheet.return_value = mock_worksheet
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key', sheet_name='MySheet')
    await sheet.authenticate()

    result = await sheet.get_worksheet('CustomSheet')

    mock_spreadsheet.worksheet.assert_called_once_with('CustomSheet')
    assert sheet._worksheet is mock_worksheet
    assert result is sheet


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_get_worksheet_uses_default_name(mock_creds, mock_authorize):
    """Test Sheet get_worksheet uses default sheet_name."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_worksheet = MagicMock()
    mock_spreadsheet.worksheet.return_value = mock_worksheet
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key', sheet_name='DefaultSheet')
    await sheet.authenticate()

    await sheet.get_worksheet()

    mock_spreadsheet.worksheet.assert_called_once_with('DefaultSheet')


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_get_worksheet_first_sheet_when_no_name(mock_creds, mock_authorize):
    """Test Sheet get_worksheet gets first sheet when no name."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_worksheet = MagicMock()
    mock_spreadsheet.get_worksheet.return_value = mock_worksheet
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key')  # No sheet_name
    await sheet.authenticate()

    await sheet.get_worksheet()

    mock_spreadsheet.get_worksheet.assert_called_once_with(0)


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_get_worksheet_auto_authenticates(mock_creds, mock_authorize):
    """Test Sheet get_worksheet auto-authenticates if needed."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_worksheet = MagicMock()
    mock_spreadsheet.get_worksheet.return_value = mock_worksheet
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key')

    # Not authenticated yet
    assert sheet._authenticated is False

    await sheet.get_worksheet()

    # Should auto-authenticate
    assert sheet._authenticated is True


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_read_all_with_headers(mock_creds, mock_authorize):
    """Test Sheet read_all with headers."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_worksheet = MagicMock()
    mock_worksheet.get_all_values.return_value = [
        ['Name', 'Email', 'Age'],
        ['John', 'john@example.com', '30'],
        ['Jane', 'jane@example.com', '25']
    ]
    mock_spreadsheet.get_worksheet.return_value = mock_worksheet
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key')
    await sheet.authenticate()
    await sheet.get_worksheet()

    rows = await sheet.read_all(has_headers=True)

    assert len(rows) == 2
    assert isinstance(rows[0], SheetRow)
    assert rows[0].headers == ['Name', 'Email', 'Age']
    assert rows[0].data == ['John', 'john@example.com', '30']


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_read_all_without_headers(mock_creds, mock_authorize):
    """Test Sheet read_all without headers."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_worksheet = MagicMock()
    mock_worksheet.get_all_values.return_value = [
        ['data1', 'data2'],
        ['data3', 'data4']
    ]
    mock_spreadsheet.get_worksheet.return_value = mock_worksheet
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key')
    await sheet.authenticate()
    await sheet.get_worksheet()

    rows = await sheet.read_all(has_headers=False)

    assert len(rows) == 2
    assert rows[0].headers == []


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_read_all_auto_gets_worksheet(mock_creds, mock_authorize):
    """Test Sheet read_all auto-gets worksheet if needed."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_worksheet = MagicMock()
    mock_worksheet.get_all_values.return_value = []
    mock_spreadsheet.get_worksheet.return_value = mock_worksheet
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key')
    await sheet.authenticate()

    # Worksheet not set yet
    assert sheet._worksheet is None

    await sheet.read_all()

    # Should auto-get worksheet
    assert sheet._worksheet is not None


@pytest.mark.asyncio
@patch('agoras.core.sheet.sheet.gspread.authorize')
@patch('agoras.core.sheet.sheet.Credentials.from_service_account_info')
async def test_sheet_update_cell(mock_creds, mock_authorize):
    """Test Sheet update_cell method."""
    mock_client = MagicMock()
    mock_spreadsheet = MagicMock()
    mock_worksheet = MagicMock()
    mock_spreadsheet.get_worksheet.return_value = mock_worksheet
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_authorize.return_value = mock_client

    sheet = Sheet('sheet-id', 'email@example.com', 'key')
    await sheet.authenticate()
    await sheet.get_worksheet()

    await sheet.update_cell(1, 1, 'new value')

    mock_worksheet.update_cell.assert_called_once_with(1, 1, 'new value')


# ScheduleSheet Tests

def test_schedulesheet_instantiation():
    """Test ScheduleSheet can be instantiated."""
    sheet = ScheduleSheet(
        sheet_id='test_id',
        client_email='test@example.com',
        private_key='test_key',
        sheet_name='test_sheet'
    )
    assert sheet is not None


def test_schedulesheet_has_required_methods():
    """Test ScheduleSheet has required methods."""
    assert hasattr(ScheduleSheet, 'authenticate')
    assert hasattr(ScheduleSheet, 'get_worksheet')
    assert hasattr(ScheduleSheet, 'process_scheduled_posts')


@pytest.mark.asyncio
@patch('agoras.core.sheet.schedule.datetime')
async def test_schedulesheet_process_posts_due_now(mock_datetime):
    """Test ScheduleSheet processes posts due now without marking published."""
    # Mock current time
    mock_now = datetime.datetime(2024, 1, 15, 14, 0, 0)
    mock_datetime.datetime.now.return_value = mock_now
    mock_datetime.datetime.strptime.return_value = datetime.datetime(2024, 1, 15)

    # Create mock row data for a post due now
    row_data = SheetRow([
        'Post text', 'http://link.com', 'img1.jpg', '', '', '',
        '15-01-2024', '14', ''  # Today at 14:00, not published
    ])

    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
        with patch.object(sheet, 'update_cell', new_callable=AsyncMock) as mock_update:
            mock_read.return_value = [row_data]

            posts = await sheet.process_scheduled_posts()

            assert len(posts) == 1
            assert posts[0]['status_text'] == 'Post text'
            assert posts[0]['_sheet_row'] == 1
            # Selection must not mark published / rewrite sheet
            mock_update.assert_not_called()


@pytest.mark.asyncio
async def test_schedulesheet_respects_max_count():
    """Test ScheduleSheet respects max_count parameter."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    # Create 5 posts all due now
    rows = []
    for i in range(5):
        rows.append(SheetRow([
            f'Post {i}', 'http://link.com', '', '', '', '',
            '15-01-2024', '14', ''
        ]))

    with patch('agoras.core.sheet.schedule.datetime') as mock_datetime:
        mock_now = datetime.datetime(2024, 1, 15, 14, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime.return_value = datetime.datetime(2024, 1, 15)

        with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
            mock_read.return_value = rows

            posts = await sheet.process_scheduled_posts(max_count=3)

            # Should only process 3 posts
            assert len(posts) == 3


@pytest.mark.asyncio
async def test_schedulesheet_skips_published_posts():
    """Test ScheduleSheet skips already published posts."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    row_data = SheetRow([
        'Post text', 'http://link.com', '', '', '', '',
        '15-01-2024', '14', 'published'  # Already published
    ])

    with patch('agoras.core.sheet.schedule.datetime') as mock_datetime:
        mock_now = datetime.datetime(2024, 1, 15, 14, 0, 0)
        mock_datetime.datetime.now.return_value = mock_now
        mock_datetime.datetime.strptime.return_value = datetime.datetime(2024, 1, 15)

        with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
            mock_read.return_value = [row_data]

            posts = await sheet.process_scheduled_posts()

            # Should skip published post
            assert len(posts) == 0


@pytest.mark.asyncio
async def test_schedulesheet_skips_insufficient_columns():
    """Test ScheduleSheet skips rows with insufficient columns."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    # Row with only 5 columns (need 9)
    row_data = SheetRow(['Post', 'http://link.com', '', '', ''])

    with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
        mock_read.return_value = [row_data]

        posts = await sheet.process_scheduled_posts()

        # Should skip row gracefully
        assert len(posts) == 0


@pytest.mark.asyncio
async def test_schedulesheet_handles_invalid_date():
    """Test ScheduleSheet handles invalid date format."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    row_data = SheetRow([
        'Post text', 'http://link.com', '', '', '', '',
        'invalid-date', '14', ''
    ])

    with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
        mock_read.return_value = [row_data]

        # Should not raise exception
        posts = await sheet.process_scheduled_posts()

        # Should skip row with invalid date
        assert len(posts) == 0


@pytest.mark.asyncio
async def test_schedulesheet_mark_as_published():
    """Test mark_as_published updates state column only."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    with patch.object(sheet, 'update_cell', new_callable=AsyncMock) as mock_update:
        await sheet.mark_as_published(3)
        mock_update.assert_called_once_with(3, 9, 'published')


@pytest.mark.asyncio
@patch('agoras.core.sheet.schedule.datetime')
async def test_schedulesheet_process_does_not_mark_published_on_select(mock_datetime):
    """Selecting due posts must leave state unpublished (no ghost publish)."""
    mock_now = datetime.datetime(2024, 1, 15, 14, 0, 0)
    mock_datetime.datetime.now.return_value = mock_now
    mock_datetime.datetime.strptime.return_value = datetime.datetime(2024, 1, 15)

    row_data = SheetRow([
        'Post text', 'http://link.com', '', '', '', '',
        '15-01-2024', '14', ''
    ])

    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
        with patch.object(sheet, 'update_cell', new_callable=AsyncMock) as mock_update:
            mock_read.return_value = [row_data]
            posts = await sheet.process_scheduled_posts()
            assert len(posts) == 1
            mock_update.assert_not_called()



@pytest.mark.asyncio
@patch('agoras.core.sheet.schedule.datetime')
async def test_schedulesheet_locale_date_warns_and_skips(mock_datetime):
    """Locale/slash date cells (strptime-incompatible) warn visibly and skip."""
    mock_now = datetime.datetime(2024, 1, 15, 14, 0, 0)
    mock_datetime.datetime.now.return_value = mock_now
    mock_datetime.datetime.strptime.side_effect = ValueError("time data does not match format")

    row_data = SheetRow(['Post', '', '', '', '', '', '3/15/2026', '14', ''])
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    with patch('agoras.core.sheet.schedule.logging.getLogger') as mock_get_logger:
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
            with patch.object(sheet, 'update_cell', new_callable=AsyncMock) as mock_update:
                mock_read.return_value = [row_data]
                posts = await sheet.process_scheduled_posts()
                assert len(posts) == 0
                mock_logger.warning.assert_called_once()
                args = mock_logger.warning.call_args.args
                assert "invalid date" in args[0]
                assert args[1] == 1  # row index
                mock_update.assert_not_called()


@pytest.mark.asyncio
@patch('agoras.core.sheet.schedule.datetime')
async def test_schedulesheet_nonstring_date_warns_and_skips(mock_datetime):
    """Non-string date cells (e.g. numbers) also warn visibly."""
    mock_now = datetime.datetime(2024, 1, 15, 14, 0, 0)
    mock_datetime.datetime.now.return_value = mock_now
    mock_datetime.datetime.strptime.side_effect = ValueError("time data does not match format")

    row_data = SheetRow(['Post', '', '', '', '', '', 20240315, '14', ''])
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    with patch('agoras.core.sheet.schedule.logging.getLogger') as mock_get_logger:
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
            mock_read.return_value = [row_data]
            posts = await sheet.process_scheduled_posts()
            assert len(posts) == 0
            mock_logger.warning.assert_called_once()


@pytest.mark.asyncio
async def test_schedulesheet_real_strptime_selects_due_post():
    """The real %d-%m-%Y parse selects a valid due row (no strptime mock)."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    row_data = SheetRow([
        'Post text', 'http://link.com', '', '', '', '',
        datetime.datetime.now().strftime("%d-%m-%Y"), datetime.datetime.now().strftime("%H"), '',
    ])
    with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
        with patch.object(sheet, 'update_cell', new_callable=AsyncMock) as mock_update:
            mock_read.return_value = [row_data]
            posts = await sheet.process_scheduled_posts()
            assert len(posts) == 1
            assert posts[0]['_sheet_row'] == 1
            mock_update.assert_not_called()


@pytest.mark.asyncio
async def test_schedulesheet_datetime_typed_cell_parses():
    """A datetime-typed cell (normalized before strptime) still selects."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    row_data = SheetRow([
        'Post text', 'http://link.com', '', '', '', '',
        datetime.datetime.now(), datetime.datetime.now().strftime("%H"), '',
    ])
    with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
        mock_read.return_value = [row_data]
        posts = await sheet.process_scheduled_posts()
        assert len(posts) == 1


@pytest.mark.asyncio
async def test_schedulesheet_day_first_ambiguity_pinned():
    """DD-MM-YYYY is the pinned contract: 05-12-2026 means 5 December."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    row_data = SheetRow([
        'Post text', 'http://link.com', '', '', '', '',
        '05-12-2026', '10', '',
    ])
    # The pinned DD-MM-YYYY reading must treat 05-12-2026 as 5 December
    # (due at the pinned clock); month-first would parse 12 May and yield zero posts.
    with patch('agoras.core.sheet.schedule.datetime') as mock_datetime:
        mock_datetime.datetime.now.return_value = datetime.datetime(2026, 12, 5, 10, 0, 0)
        mock_datetime.datetime.strptime.side_effect = datetime.datetime.strptime
        with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
            with patch.object(sheet, 'update_cell', new_callable=AsyncMock) as mock_update:
                mock_read.return_value = [row_data]
                posts = await sheet.process_scheduled_posts()
                assert len(posts) == 1
                assert posts[0]['_sheet_row'] == 1
                mock_update.assert_not_called()


@pytest.mark.asyncio
async def test_schedulesheet_skips_settled_states():
    """Failed, skipped, or hand-typed states are not due; no duplicate posts."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')
    rows = [
        SheetRow(['failed post', '', '', '', '', '', '15-01-2024', '14', 'failed']),
        SheetRow(['skipped post', '', '', '', '', '', '15-01-2024', '14', 'skipped']),
        SheetRow(['hand typed', '', '', '', '', '', '15-01-2024', '14', 'Published']),
    ]

    with patch('agoras.core.sheet.schedule.datetime') as mock_datetime:
        mock_datetime.datetime.now.return_value = datetime.datetime(2024, 1, 15, 14, 0, 0)
        mock_datetime.datetime.strptime.return_value = datetime.datetime(2024, 1, 15)
        with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
            mock_read.return_value = rows
            posts = await sheet.process_scheduled_posts()

    assert posts == []


@pytest.mark.asyncio
async def test_schedulesheet_explicit_pending_is_due():
    """An explicit ``pending`` state is still due."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')
    rows = [SheetRow(['pending post', '', '', '', '', '', '15-01-2024', '14', 'pending'])]

    with patch('agoras.core.sheet.schedule.datetime') as mock_datetime:
        mock_datetime.datetime.now.return_value = datetime.datetime(2024, 1, 15, 14, 0, 0)
        mock_datetime.datetime.strptime.return_value = datetime.datetime(2024, 1, 15)
        with patch.object(sheet, 'read_all', new_callable=AsyncMock) as mock_read:
            mock_read.return_value = rows
            posts = await sheet.process_scheduled_posts()

    assert len(posts) == 1


@pytest.mark.asyncio
async def test_schedulesheet_mark_as_failed_parks_the_row():
    """A failed post is parked in the state column so it stops re-queueing."""
    sheet = ScheduleSheet('sheet-id', 'email@example.com', 'key')

    with patch.object(sheet, 'update_cell', new_callable=AsyncMock) as mock_update:
        await sheet.mark_as_failed(4)
        mock_update.assert_called_once_with(4, 9, 'failed')
