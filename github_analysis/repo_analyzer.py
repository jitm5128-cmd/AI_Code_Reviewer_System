
import os
import base64
import requests

from urllib.parse import urlparse, quote
from pathlib import Path
from dotenv import load_dotenv

from analyzer.complexity_analyzer import analyze_complexity


PROJECT_DIR = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_DIR / ".env")

API_URL = "https://api.github.com"

MAX_FILE_SIZE = 100_000

EXCLUDED_FOLDERS = {
    ".git",
    "venv",
    ".venv",
    "node_modules",
    "__pycache__",
    "site-packages",
    "build",
    "dist"
}


def get_headers():

    headers = {
        "Accept": "application/vnd.github+json"
    }

    token = os.getenv("GITHUB_TOKEN")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers


def parse_github_url(repo_url):

    parsed = urlparse(repo_url.strip())

    if (
        parsed.scheme != "https"
        or parsed.netloc.lower() != "github.com"
    ):
        raise ValueError(
            "Enter a valid HTTPS GitHub repository URL."
        )

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2:
        raise ValueError(
            "Use the repository URL, not a file or branch URL."
        )

    owner = parts[0]
    repo = parts[1].removesuffix(".git")

    if not owner or not repo:
        raise ValueError("Invalid repository URL.")

    return owner, repo


def github_request(url, params=None):

    response = requests.get(
        url,
        headers=get_headers(),
        params=params,
        timeout=20
    )

    if response.status_code == 404:
        raise ValueError(
            "Repository or file not found."
        )

    if response.status_code in [403, 429]:
        raise RuntimeError(
            "GitHub access denied or API rate limit reached."
        )

    response.raise_for_status()

    return response.json()


def get_repository_files(repo_url):

    owner, repo = parse_github_url(repo_url)

    repo_api = f"{API_URL}/repos/{owner}/{repo}"

    repository = github_request(repo_api)

    if repository.get("private"):
        raise ValueError(
            "Only public repositories are supported."
        )

    branch = repository["default_branch"]

    branch_info = github_request(
        f"{repo_api}/branches/{quote(branch, safe='')}"
    )

    commit_sha = branch_info["commit"]["sha"]

    tree = github_request(
        f"{repo_api}/git/trees/{commit_sha}",
        params={"recursive": "1"}
    )

    python_files = []

    for item in tree.get("tree", []):

        path = item.get("path", "")
        parts = path.split("/")

        if any(
            folder in EXCLUDED_FOLDERS
            for folder in parts
        ):
            continue

        if (
            item.get("type") == "blob"
            and item.get("mode") != "120000"
            and path.endswith(".py")
            and item.get("size", 0) <= MAX_FILE_SIZE
        ):
            python_files.append(path)

    return {
        "owner": owner,
        "repository": repo,
        "branch": branch,
        "commit_sha": commit_sha,
        "files": python_files,
        "truncated": tree.get("truncated", False)
    }


def get_file_content(owner, repo, path, commit_sha):

    encoded_path = quote(path, safe="/")

    url = (
        f"{API_URL}/repos/{owner}/{repo}"
        f"/contents/{encoded_path}"
    )

    data = github_request(
        url,
        params={"ref": commit_sha}
    )

    if data.get("encoding") != "base64":
        raise ValueError(
            "Unsupported file encoding."
        )

    decoded = base64.b64decode(
        data.get("content", "")
    )

    if len(decoded) > MAX_FILE_SIZE:
        raise ValueError("File exceeds size limit.")

    return decoded.decode("utf-8", errors="replace")



def analyze_repository(
    repo_url,
    max_files=10,
    progress_callback=None
):

    repo_data = get_repository_files(repo_url)

    owner = repo_data["owner"]
    repo = repo_data["repository"]
    commit_sha = repo_data["commit_sha"]

    max_files = max(1, min(int(max_files), 20))

    files = repo_data["files"][:max_files]

    results = []
    errors = []

    for index, path in enumerate(files):

        try:

            code = get_file_content(
                owner,
                repo,
                path,
                commit_sha
            )

            complexity = analyze_complexity(code)

            results.append({
                "file": path,
                "lines": len(code.splitlines()),
                "complexity": complexity,
                "security_issues": "N/A"
            })

        except Exception as error:

            errors.append({
                "file": path,
                "error": str(error)
            })

        finally:

            if progress_callback:
                progress_callback(
                    (index + 1) / len(files)
                )

    return {
        "repository": f"{owner}/{repo}",
        "branch": repo_data["branch"],
        "commit_sha": commit_sha,
        "total_python_files": len(repo_data["files"]),
        "selected_files": len(files),
        "analyzed_files": len(results),

        "total_lines": sum(
            item["lines"] for item in results
        ),

        "total_security_issues": "N/A",

        "truncated": repo_data["truncated"],
        "results": results,
        "errors": errors
    }
