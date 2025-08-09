from urllib.parse import quote_plus


class SocialSharingConfig:

    PRODUCTION_URL = ""

    LINKEDIN_TITLE = ""
    LINKEDIN_SUMMARY = "Gemini-powered report structuring demo"

    @classmethod
    def get_sharing_context(cls, request_url_root):

        page_url = request_url_root.rstrip("/")

        share_url_for_sharing = (
            cls.PRODUCTION_URL if "localhost" in page_url else page_url
        )

        return {
            "share_url": page_url,
            "share_url_for_sharing": share_url_for_sharing,
            "share_url_encoded": quote_plus(share_url_for_sharing),
            "linkedin_title": quote_plus(cls.LINKEDIN_TITLE),
            "linkedin_summary": quote_plus(cls.LINKEDIN_SUMMARY),
        }
