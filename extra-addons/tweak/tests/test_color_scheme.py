from odoo.tests import TransactionCase, HttpCase, tagged, new_test_user
from odoo import Command
import json
from uuid import uuid4


@tagged("post_install", "-at_install")
class TestTweakColorSchemeField(TransactionCase):
    def test_default_color_scheme_is_light(self):
        user = new_test_user(self.env, "scheme_default", password="scheme")
        self.assertEqual(user.tweak_color_scheme, "light")

    def test_action_set_color_scheme_persists_and_returns_reload(self):
        user = new_test_user(self.env, "scheme_write", password="scheme")
        action = user.action_tweak_set_color_scheme("dark")
        self.assertEqual(user.tweak_color_scheme, "dark")
        self.assertEqual(action.get("type"), "ir.actions.client")
        self.assertEqual(action.get("tag"), "reload")
        action_light = user.action_tweak_set_color_scheme("light")
        self.assertEqual(user.tweak_color_scheme, "light")
        self.assertEqual(action_light.get("tag"), "reload")

    def test_invalid_scheme_falls_back_to_light(self):
        user = new_test_user(self.env, "scheme_bad", password="scheme")
        user.action_tweak_set_color_scheme("nope")
        self.assertEqual(user.tweak_color_scheme, "light")
