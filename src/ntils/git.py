
def checkout(folder_path: str, commit_sha: str) -> None:
    """
    Checks out a specific commit in a Git repository.

    :param folder_path: Path to the local Git repository.
    :param commit_sha: The commit SHA to check out.
    """
    try:
        # Run the git checkout command
        subprocess.run(["git", "-C", folder_path, "checkout", commit_sha], check=True)
        print(f"Checked out commit {commit_sha} in repository at {folder_path}.")
    except subprocess.CalledProcessError as e:
        print(f"Error during checkout: {e}")

import subprocess

def get_branches_at_commit(folder_path: str, commit_sha: str) -> list[str]:
    """
    Gets the branches (local and remote) that are located exactly at a specific commit in a Git repository.

    :param folder_path: Path to the local Git repository.
    :param commit_sha: The commit SHA to check.
    :return: A list of branch names located at the commit.
    """
    try:
        # Run the git for-each-ref command to find branches at the exact commit
        result = subprocess.run(
            ["git", "-C", folder_path, "for-each-ref", "--format=%(refname:short)",
             "--points-at", commit_sha, "refs/heads/", "refs/remotes/"],
            check=True, capture_output=True, text=True
        )
        branches = result.stdout.splitlines()
        return branches
    except subprocess.CalledProcessError as e:
        print(f"Error getting branches at exact commit {commit_sha}: {e}")
        return []



def get_current_branch(folder_path: str) -> str:
    """
    Gets the current branch name of a Git repository.

    :param folder_path: Path to the local Git repository.
    :return: The name of the current branch.
    """
    try:
        # Run the git rev-parse command to get the current branch
        result = subprocess.run(["git", "-C", folder_path, "rev-parse", "--abbrev-ref", "HEAD"], check=True, capture_output=True, text=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error getting current branch: {e}")
        return None

def get_current_commit_sha(folder_path: str) -> str:
    """
    Gets the current commit SHA of a Git repository.

    :param folder_path: Path to the local Git repository.
    :return: The SHA of the current commit.
    """
    try:
        # Run the git rev-parse command to get the current commit SHA
        result = subprocess.run(["git", "-C", folder_path, "rev-parse", "HEAD"], check=True, capture_output=True, text=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error getting current commit SHA: {e}")
        return None

def get_branch_sha(folder_path: str, branch_name: str) -> str:
    """
    Gets the commit SHA of a specific branch in a Git repository.

    :param folder_path: Path to the local Git repository.
    :param branch_name: The name of the branch.
    :return: The SHA of the branch's latest commit.
    """
    try:
        # Run the git rev-parse command to get the branch SHA
        result = subprocess.run(
            ["git", "-C", folder_path, "rev-parse", branch_name],
            check=True, capture_output=True, text=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error getting branch SHA for {branch_name}: {e}")
        return None


def get_most_recent_common_commit(folder_path: str, commit_sha_1: str, commit_sha_2: str) -> str:
    """
    Given two commit SHAs, this function finds the most recent common commit in a Git repository.
    """
    try:
        # Run the git merge-base command to find the most recent common commit
        result = subprocess.run(
            ["git", "-C", folder_path, "merge-base", commit_sha_1, commit_sha_2],
            check=True, capture_output=True, text=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error getting most recent common commit between {commit_sha_1} and {commit_sha_2}: {e}")
        return None


def diff(folder_path: str, commit_sha_1: str, commit_sha_2: str) -> str:
    """
    Gets the diff between two commits in a Git repository.

    :param folder_path: Path to the local Git repository.
    :param commit_sha_1: The SHA of the first commit.
    :param commit_sha_2: The SHA of the second commit.
    :return: The diff output.
    """
    try:
        # Run the git diff command to get the diff between the two commits
        result = subprocess.run(
            ["git", "-C", folder_path, "diff", commit_sha_1, commit_sha_2],
            check=True, capture_output=True, text=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error getting diff between commits {commit_sha_1} and {commit_sha_2}: {e}")
        return ""