import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from handlers.start import cmd_start
from routers.learning import finish
from routers.menu import menu_action


class BotFlowTests(unittest.IsolatedAsyncioTestCase):
    async def test_start_returns_registered_user_to_menu(self):
        message=SimpleNamespace(from_user=SimpleNamespace(id=101),answer=AsyncMock())
        state=SimpleNamespace(clear=AsyncMock())
        with patch("handlers.start.database.profile",return_value={"user_id":101}):
            await cmd_start(message,state)
        state.clear.assert_awaited_once()
        message.answer.assert_awaited_once()
        text=message.answer.await_args.args[0]
        markup=message.answer.await_args.kwargs["reply_markup"]
        self.assertIn("З поверненням",text)
        callbacks={button.callback_data for row in markup.inline_keyboard for button in row}
        self.assertIn("menu:learn",callbacks)
        self.assertNotIn("register",callbacks)

    async def test_start_keeps_registration_for_new_user(self):
        message=SimpleNamespace(from_user=SimpleNamespace(id=202),answer=AsyncMock())
        state=SimpleNamespace(clear=AsyncMock())
        with patch("handlers.start.database.profile",return_value=None):
            await cmd_start(message,state)
        markup=message.answer.await_args.kwargs["reply_markup"]
        self.assertEqual(markup.inline_keyboard[0][0].callback_data,"register")

    async def test_finish_edits_photo_caption_after_last_visual_question(self):
        state=SimpleNamespace(
            get_data=AsyncMock(return_value={"session_id":7,"correct":1,"items":["x"],"kind":"review","errors":[]}),
            clear=AsyncMock(),
        )
        message=SimpleNamespace(photo=[object()],edit_caption=AsyncMock(),edit_text=AsyncMock())
        callback=SimpleNamespace(message=message)
        with patch("routers.learning.database.finish_session"):
            await finish(callback,state)
        message.edit_caption.assert_awaited_once()
        message.edit_text.assert_not_awaited()
        self.assertIn("Повторення завершено",message.edit_caption.await_args.args[0])
        state.clear.assert_awaited_once()

    async def test_finish_edits_text_message_normally(self):
        state=SimpleNamespace(
            get_data=AsyncMock(return_value={"session_id":8,"correct":1,"items":["x"],"kind":"review","errors":[]}),
            clear=AsyncMock(),
        )
        message=SimpleNamespace(photo=None,edit_caption=AsyncMock(),edit_text=AsyncMock())
        with patch("routers.learning.database.finish_session"):
            await finish(SimpleNamespace(message=message),state)
        message.edit_text.assert_awaited_once()
        message.edit_caption.assert_not_awaited()

    async def test_menu_home_works_from_a_photo_caption(self):
        message=SimpleNamespace(photo=[object()],edit_caption=AsyncMock(),edit_text=AsyncMock())
        callback=SimpleNamespace(data="menu:home",from_user=SimpleNamespace(id=101),message=message,answer=AsyncMock())
        state=SimpleNamespace(clear=AsyncMock())
        await menu_action(callback,state)
        callback.answer.assert_awaited_once()
        state.clear.assert_awaited_once()
        message.edit_caption.assert_awaited_once()
        message.edit_text.assert_not_awaited()


if __name__=="__main__": unittest.main()
