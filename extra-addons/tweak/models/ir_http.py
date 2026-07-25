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

    def _tweak_brand_token_style(self):
        company = self._tweak_resolve_paint_company()
        if not company:
            return ""
        # Ticket 02: live aliases follow light pair. Ticket 03 binds color_scheme().
        scheme = "light"
        try:
            scheme = self.color_scheme() or "light"
        except Exception:
            scheme = "light"
        # Until ticket 03 enables dark, color_scheme() is always light — still call it
        # so the seam is ready.
        return company._tweak_root_css(scheme=scheme)

    def webclient_rendering_context(self):
        context = super().webclient_rendering_context()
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
        return result
