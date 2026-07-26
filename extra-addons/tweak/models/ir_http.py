from odoo import models
from odoo.http import request


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    def _tweak_resolve_paint_company(self, user=None, cids_cookie=None):
        """Paint company = first cids id ∩ allowed companies, else user.company_id."""
        user = user or self.env.user
        if cids_cookie is None and request:
            cids_cookie = request.httprequest.cookies.get("cids")
        allowed_ids = set(user._get_company_ids())
        if cids_cookie:
            for part in str(cids_cookie).replace(",", "-").split("-"):
                part = part.strip()
                if not part.isdigit():
                    continue
                cid = int(part)
                if cid in allowed_ids:
                    return self.env["res.company"].browse(cid).exists() or user.company_id
        return user.company_id

    def color_scheme(self):
        user = self.env.user
        if user and not user._is_public() and hasattr(user, "tweak_color_scheme"):
            scheme = user.tweak_color_scheme or "light"
            return "dark" if scheme == "dark" else "light"
        return "light"

    def _tweak_mirror_color_scheme_cookie(self, scheme):
        if not request:
            return
        request.future_response.set_cookie(
            "color_scheme",
            scheme,
            max_age=60 * 60 * 24 * 365,
            path="/",
        )

    def _tweak_brand_token_style(self):
        company = self._tweak_resolve_paint_company()
        if not company:
            return ""
        scheme = self.color_scheme()
        return company._tweak_root_css(scheme=scheme)

    def webclient_rendering_context(self):
        context = super().webclient_rendering_context()
        scheme = context.get("color_scheme") or self.color_scheme()
        self._tweak_mirror_color_scheme_cookie(scheme)
        context["tweak_brand_token_style"] = self._tweak_brand_token_style()
        return context

    def session_info(self):
        result = super().session_info()
        user_companies = result.get("user_companies")
        if not user_companies:
            return result
        allowed = user_companies.get("allowed_companies") or {}
        Company = self.env["res.company"].sudo()
        for cid, data in allowed.items():
            company = Company.browse(int(cid))
            if company.exists():
                data["tweak_brand_tokens"] = company._tweak_brand_token_map()
                data["has_tweak_home_background"] = bool(company.tweak_home_background)
        if self.env.user and not self.env.user._is_public():
            result["tweak_color_scheme"] = self.color_scheme()
            result["tweak_apps_sidebar_mode"] = self.env.user.tweak_apps_sidebar_mode
        return result

    @classmethod
    def _post_logout(cls):
        super()._post_logout()
        request.future_response.set_cookie("color_scheme", max_age=0)
