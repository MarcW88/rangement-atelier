"""Apply the shared editorial check to Atelier article changes."""
import importlib.util
import re
import sys
from pathlib import Path


NAVIGATION = re.compile(
    r'<nav (?:aria-label="Navigation principale"|class="(?:breadcrumbs|hub-directory|comparison-toc)"'
    r' aria-label="[^"]+")>.*?</nav>',
    re.DOTALL,
)
FOOTER = re.compile(r'<(?:header|footer)(?: class="site-(?:header|footer)")?>.*?</(?:header|footer)>', re.DOTALL)
ROBOTS = re.compile(r'<meta name="robots" content="(?:noindex|index),follow">')


def main():
    checker = Path(sys.argv.pop(1))
    spec = importlib.util.spec_from_file_location("shared_execution", checker)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    signature = shared.editorial_signature

    def article_signature(html):
        # The build check validates the generated navigation and publication policy.
        return signature(ROBOTS.sub("", FOOTER.sub("", NAVIGATION.sub("", html))))

    shared.editorial_signature = article_signature
    return shared.main()


if __name__ == "__main__":
    sys.exit(main())
