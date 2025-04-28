import hashlib
import json


def hash_password(data: str):
    h = hashlib.sha256(data.encode('utf-8'))
    return int(h.hexdigest()[:8], 16)  # slice for 64 bits


def get_page_offset(page, per_page):
    _page = page - 1
    start = _page * per_page
    end = (_page + 1) * per_page
    return start, end


def get_role_permissions(permissions: str):
    perm = json.loads(permissions)
    return perm


def get_role_data(permissions: str):
    perm = ""
    file_name = "role_" + permissions + ".json"
    with open(file_name, "r") as file:
        perm = file.read()
    return perm
