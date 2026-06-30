import os
import sys
import sqlite3
from selenium import webdriver
from selenium.webdriver.common.by import By
from pathlib import Path
from exceptions import SysArgNotFoundError

def get_firefox_profile(profile_name) -> Path:
    appdata_path = Path(os.getenv("APPDATA"))

    profiles: list[Path] = [f for f in (appdata_path / "Mozilla" / "Firefox" / "Profiles").iterdir() if f.is_dir()]
    specified_profile = None
    for p in profiles:
        if p.name.startswith(profile_name):
            specified_profile = p
            break
    if not specified_profile:
        print("profile not found!")
        sys.exit(0)
    return specified_profile

def get_swarm_sim_cookies(profile_name: str) -> list[dict]:
    conn = sqlite3.connect(get_firefox_profile(profile_name) / "cookies.sqlite")
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM moz_cookies WHERE host = "www.swarmsim.com";')
    cookies = []
    for cookie in cursor.fetchall():
        cookies.append({
            "name": cookie[2],
            "value": cookie[3],
            "domain": cookie[4]
        })
    return cookies

def get_swarm_sim_local_storage(profile_name: str)  -> dict:
    conn = sqlite3.connect(get_firefox_profile(profile_name) / "storage" / "default" / "https+++www.swarmsim.com" / "ls" / "data.sqlite")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM data;")
    storage_data = {}
    for d in cursor.fetchall():
        storage_data[d[0]] = d[5].decode()
    return storage_data

def go_to_tab(name: str):
    driver.find_element(By.XPATH, f"//a[starts-with(@href, '#/tab/{name}') and @class = 'ng-binding']").click()

def go_to_unit_name(tab_name: str, unit_name: str):
    go_to_tab(tab_name)
    driver.find_element(By.XPATH, f"//table[contains(concat(' ',normalize-space(@class),' '),' unit-table ')]//a[@href = '#/tab/{tab_name}/unit/{unit_name}']").click()

def go_to_unit_pos(tab_name: str, unit_pos: int):
    go_to_tab(tab_name)
    units = driver.find_elements(By.XPATH, f"//table[contains(concat(' ',normalize-space(@class),' '),' unit-table ')]//a[starts-with(@href, '#/tab/{tab_name}/unit/')]")
    units[unit_pos].click()

try:
    profile_name = sys.argv[1]
except IndexError:
    raise SysArgNotFoundError(1)
swarm_sim_cookies = get_swarm_sim_cookies(profile_name)
swarm_sim_local_storage = get_swarm_sim_local_storage(profile_name)

driver = webdriver.Firefox()

driver.get("https://www.swarmsim.com")

for cookie in swarm_sim_cookies:
    driver.add_cookie(cookie)

for key, value in swarm_sim_local_storage.items():
    driver.execute_script(f"window.localStorage.setItem('{key}', '{value}');")

driver.refresh()