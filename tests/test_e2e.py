"""Real Chromium regression tests of the checked-out static site. No real submissions."""
from pathlib import Path
import functools, http.server, threading, re, json, os
from urllib.parse import parse_qs, quote
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{server.server_port}/index.html"
results = []
def passed(name):
    results.append(name)
    print("PASS:", name, flush=True)
def fill_page(page, value=5, focus="software"):
    for q in page.locator(".q").all():
        key = q.locator("input[data-answer]").first.get_attribute("data-answer")
        if key.startswith("pair"):
            n = 3 if value else 0
        elif re.match(r"^(software|data|cyber|chip|embedded|robot|power|mechanic|civil|industrial|chemical|env)[0-3]$", key):
            n = value if not focus or key.startswith(focus) else 1
        else:
            n = value
        q.locator(f'label:has(input[data-answer][value="{n}"])').click()
        assert q.locator(f'input[data-answer][value="{n}"]').is_checked(), f"Label click failed for {key}"
def next_page(page):
    page.locator('[data-action="next"]').click()
def finish(page, value=5, focus="software"):
    for _ in range(10):
        if not page.locator('[data-action="next"]').count(): break
        fill_page(page, value, focus)
        next_page(page)
    assert not page.locator('[data-action="next"]').count(), "Survey did not finish"
def no_overflow(page):
    overflow=page.evaluate("""() => ({width:innerWidth, scroll:document.documentElement.scrollWidth, offending:[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>innerWidth+1||r.left< -1)}).slice(0,12).map(e=>({tag:e.tagName,cls:e.className,txt:(e.textContent||'').slice(0,65),right:Math.round(e.getBoundingClientRect().right)}))})""")
    assert overflow["scroll"] <= overflow["width"] + 1, f"Horizontal overflow: {overflow}"
with sync_playwright() as p:
    launch={"headless":True}
    if os.environ.get("CHROMIUM_PATH"): launch["executable_path"]=os.environ["CHROMIUM_PATH"]
    browser = p.chromium.launch(**launch)
    for width,height in [(1440,900),(390,844),(320,720)]:
        context = browser.new_context(viewport={"width":width,"height":height}, accept_downloads=True)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e:errors.append(str(e)))
        page.goto(URL)
        expect(page.get_by_role("heading",name="Bắt đầu từ chính em")).to_be_visible()
        no_overflow(page)
        expect(page.locator("[data-grade]")).to_have_count(24)
        assert all(not i.get_attribute("required") for i in page.locator("[data-grade]").all())
        page.locator("#score_10_1_math").fill("11")
        next_page(page)
        expect(page.get_by_role("heading",name="Bắt đầu từ chính em")).to_be_visible()
        expect(page.locator("#grade-error")).to_be_visible()
        page.locator("#score_10_1_math").fill("abc")
        next_page(page)
        expect(page.locator("#grade-error")).to_be_visible()
        page.locator("#score_10_1_math").fill("8,75")
        page.locator("#score_10_2_math").fill("8.85")
        page.locator("#score_11_1_phys").fill("0")
        page.locator("#score_11_2_phys").fill("10")
        assert page.locator("#score_12_2_math").input_value()==""
        no_overflow(page)
        page.locator("#nickname").fill("QA_PRIVATE_NAME")
        page.locator("#notes").fill("QA_PRIVATE_NOTE")
        next_page(page)
        page.locator('[data-action="back"]').click()
        assert page.locator("#score_10_1_math").input_value()=="8,75"
        assert page.locator("#score_10_2_math").input_value()=="8.85"
        assert page.locator("#score_12_2_math").input_value()==""
        next_page(page)
        expect(page.locator("#status")).to_be_visible()
        next_page(page)
        expect(page.locator("#error")).to_contain_text("18")
        fill_page(page)
        assert "18 / 138" in page.locator("#status").inner_text()
        next_page(page)
        no_overflow(page)
        page.locator('[data-action="back"]').click()
        expect(page.locator('input[data-answer="r0"][value="5"]')).to_be_checked()
        next_page(page)
        for _ in range(10):
            if not page.locator('[data-action="next"]').count(): break
            no_overflow(page)
            if page.locator("[data-answer='ai0']").count():
                expect(page.locator('input[type="checkbox"][disabled]')).to_be_disabled()
                page.locator('input[data-quiz="quiz4"][value="0"]').check()
            fill_page(page)
            next_page(page)
        expect(page.locator(".rankcard").first).to_contain_text("Kỹ thuật phần mềm")
        expect(page.get_by_text("NGÀNH DUY NHẤT ĐƯỢC ĐỀ XUẤT",exact=True)).to_have_count(1)
        assert page.locator("#save-status").inner_text().startswith("Chưa có kết nối")
        math_report=page.locator(".grade-summary-card").filter(has_text="Toán")
        expect(math_report).to_contain_text("8,75")
        expect(math_report).to_contain_text("8,85")
        expect(math_report).to_contain_text("TB 8,8/10")
        expect(math_report).to_contain_text("2/6 học kỳ")
        phys_report=page.locator(".grade-summary-card").filter(has_text="Vật lý")
        expect(phys_report).to_contain_text("TB 5/10")
        expect(page.locator(".grade-summary-card")).to_have_count(2)
        no_overflow(page)
        page.locator("details").filter(has=page.locator("summary",has_text="Nguồn tham khảo")).locator("summary").click()
        no_overflow(page)
        page.locator("details").filter(has=page.locator("summary",has_text="Nguồn tham khảo")).locator("summary").click()
        with page.expect_download() as download:
            page.locator('[data-action="download"]').click()
        report = Path(download.value.path()).read_text(encoding="utf-8")
        assert "Kỹ thuật phần mềm" in report and "QA_PRIVATE_NAME" not in report and "QA_PRIVATE_NOTE" not in report
        page.emulate_media(media="print")
        assert page.pdf().startswith(b"%PDF")
        page.emulate_media(media="screen")
        page.locator('[data-step="1"]').click()
        page.locator('input[data-answer="r0"][value="1"]').check(force=True)
        page.locator('[data-step="9"]').click()
        expect(page.get_by_text("NGÀNH DUY NHẤT ĐƯỢC ĐỀ XUẤT",exact=True)).to_have_count(1)
        page.on("dialog",lambda d:d.accept())
        page.locator('[data-action="reset"]').click()
        expect(page.get_by_role("heading",name="Bắt đầu từ chính em")).to_be_visible()
        assert page.locator("#nickname").input_value()==""
        assert page.locator("#score_10_1_math").input_value()==""
        assert not errors,errors
        passed(f"full survey, validation, back, report, TXT, PDF, edit, reset @ {width}px")
        context.close()
    context=browser.new_context()
    page=context.new_page()
    page.goto(URL)
    page.locator('[data-draft]').check()
    page.locator("#nickname").fill("PRIVATE")
    page.locator("#dob").fill("2000-01-01")
    page.locator("#score_12_1_math").fill("9,75")
    next_page(page)
    fill_page(page)
    next_page(page)
    page.reload()
    expect(page.locator("#status")).to_contain_text("18 / 138")
    page.locator('[data-step="0"]').click()
    assert page.locator("#nickname").input_value()=="" and page.locator("#dob").input_value()==""
    assert page.locator("#score_12_1_math").input_value()==""
    page.locator('[data-draft]').uncheck()
    assert page.evaluate("sessionStorage.getItem('career-assessment-draft-2.1') === null")
    passed("opt-in draft restores responses, not identifiers; opt-out clears draft")
    context.close()
    for name,value,focus in [("all unknown",0,None),("all neutral",3,None),("all high equal",5,None)]:
        context=browser.new_context()
        page=context.new_page()
        page.goto(URL)
        finish(page,value,focus)
        expect(page.get_by_text("Chưa thể đề xuất một ngành cụ thể",exact=True)).to_be_visible()
        passed(name+" does not force a major")
        context.close()
    context=browser.new_context()
    context.add_init_script("Object.defineProperty(Crypto.prototype,'randomUUID',{value:undefined, configurable:true});")
    page=context.new_page()
    page.goto(URL)
    finish(page)
    expect(page.get_by_text("NGÀNH DUY NHẤT ĐƯỢC ĐỀ XUẤT",exact=True)).to_have_count(1)
    passed("fallback without crypto.randomUUID")
    context.close()
    context=browser.new_context()
    page=context.new_page()
    submissions=[]
    endpoint="https://script.google.com/macros/s/QA_FAKE/exec"
    def mock(route):
        submissions.append(route.request.post_data or "")
        route.fulfill(status=200,content_type="text/html",body="<html>Mock only</html>")
    page.route(endpoint,mock)
    page.goto(URL+"#save="+quote(endpoint,safe="")+"&code="+"a"*32)
    for _ in range(10):
        if not page.locator('[data-action="next"]').count(): break
        fill_page(page)
        if page.locator('[data-check="saveConsent"]').count():
            page.locator('[data-check="saveConsent"]').check()
        next_page(page)
    page.wait_for_timeout(1000)
    assert len(submissions)==1,submissions
    sent=json.loads(parse_qs(submissions[0])["payload"][0])
    assert sent["consent"] is True and len(sent["answers"])==138 and sent["version"]=="2.1"
    page.locator('[data-step="1"]').click()
    page.locator('input[data-answer="r0"][value="1"]').check(force=True)
    page.locator('[data-step="9"]').click()
    page.wait_for_timeout(400)
    assert len(submissions)==1,"Edited answers must not silently submit again"
    passed("mock Sheets POST, explicit consent, no unsolicited resubmit")
    context.close()
    browser.close()
server.shutdown()
print(f"{len(results)} end-to-end scenarios passed")
