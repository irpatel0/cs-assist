"""Sequential browser walkthrough. Run the module against its shared test database."""
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


@pytest.fixture
def browser(live_server):
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    with webdriver.Chrome(options=options) as driver:
        yield driver


@pytest.fixture
def instructor1():
    return dict(username="john", password="strongpassword", first_name="John", last_name="Lee",
                email="john@wpi.edu", wpi_id="345345345", phone="1231231231")


@pytest.fixture
def student1():
    return dict(username="sam", password="alsostrongpassword", first_name="Sam", last_name="Shah",
                email="sam@wpi.edu", wpi_id="345345678", phone="1231231890")


def find(browser, selector):
    return WebDriverWait(browser, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))


def fill(browser, **fields):
    for name, value in fields.items():
        field = find(browser, f'[name="{name}"]')
        if field.tag_name == "select":
            Select(field).select_by_visible_text(value)
        else:
            field.clear()
            field.send_keys(value)


def submit(browser, message):
    find(browser, '[name="submit"]').click()
    WebDriverWait(browser, 10).until(EC.text_to_be_present_in_element((By.TAG_NAME, "body"), message))


def login(browser, live_server, user, role):
    browser.get(live_server + "/user/login")
    fill(browser, username=user["username"], password=user["password"])
    find(browser, '[name="remember_me"]').click()
    submit(browser, f"Welcome {role} - {user['first_name']}")


def test_register_instructor(browser, live_server, instructor1):
    browser.get(live_server + "/instructor/register")
    fill(browser, **instructor1, password2=instructor1["password"])
    submit(browser, "Congratulations, you are now a registered instructor user!")


def test_register_student(browser, live_server, student1):
    browser.get(live_server + "/student/studentregister")
    fill(browser, **student1, password2=student1["password"], GPA="4.0", graduation_date="2026")
    fill(browser, **{"courses-0-course": "CS3733 - Software Engineering", "courses-0-grade": "A"})
    find(browser, '[name="courses-0-sa_experience"]').click()
    submit(browser, "Congratulations, you are now a registered student user!")


def test_login_form(browser, live_server, instructor1):
    login(browser, live_server, instructor1, "Instructor")
    assert browser.current_url.endswith("/instructor_index")


def test_create_course_section(browser, live_server, instructor1):
    login(browser, live_server, instructor1, "Instructor")
    find(browser, '[name="create-course-section"]').click()
    fill(browser, course_number="CS3733 - Software Engineering", section="BL01", year="2025", term="C-Term")
    submit(browser, "The new course has successfully posted!")
    assert "CS3733 - BL01 - 2025C" in browser.find_element(By.TAG_NAME, "body").text


def test_create_position(browser, live_server, instructor1):
    login(browser, live_server, instructor1, "Instructor")
    find(browser, 'a[href$="/create_position"]').click()
    fill(browser, num_SAs="3", min_GPA="3.5", min_grade="B")
    submit(browser, "The new position has been successfully added!")
    find(browser, 'button[id^="button-"]').click()
    details = browser.find_element(By.TAG_NAME, "body").text
    assert "Number of SAs: 3" in details
    assert "Minimum GPA: 3.5" in details
    assert "Minimum Grade: B" in details


def test_apply(browser, live_server, student1):
    login(browser, live_server, student1, "Student")
    find(browser, 'a[href$="/apply"]').click()
    fill(browser, grade="B", year_taken="2024", term_taken="B-Term")
    submit(browser, "You have successfully applied for the course!")


def test_assign(browser, live_server, instructor1):
    login(browser, live_server, instructor1, "Instructor")
    find(browser, 'button[id^="view-applicants-"]').click()
    assign = (By.XPATH, "//tr[td/a[normalize-space()='Sam Shah']]//button[starts-with(@id,'accept-btn-')]")
    WebDriverWait(browser, 10).until(EC.element_to_be_clickable(assign)).click()
    WebDriverWait(browser, 10).until(EC.text_to_be_present_in_element(
        (By.TAG_NAME, "body"), "Student successfully assigned to SA position"
    ))


def test_view_profile(browser, live_server, student1):
    login(browser, live_server, student1, "Student")
    find(browser, '[name="actions"]').click()
    find(browser, '[name="std-prof"]').click()
    assert "Profile - sam" in browser.find_element(By.TAG_NAME, "body").text
    find(browser, '[name="go-back"]').click()
    assert "Welcome Student - Sam" in browser.find_element(By.TAG_NAME, "body").text
