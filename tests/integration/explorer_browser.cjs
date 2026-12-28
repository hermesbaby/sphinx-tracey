const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");

(async () => {
  const browser = await chromium.launch({
    ...(process.env.TRACEY_CHROMIUM ? {executablePath: process.env.TRACEY_CHROMIUM} : {}),
    args: ["--no-sandbox"],
  });
  try {
    const page = await browser.newPage();
    const errors = [], remote=[];
    page.on("pageerror", e => errors.push(String(e)));
    await page.route(/^https?:/, route => {remote.push(route.request().url());return route.abort();});
    await page.goto(pathToFileURL(process.argv[2]).href);
    const roots=page.locator(".tracey-explorer");
    assert.equal(await roots.count(),2);
    const first=roots.nth(0), second=roots.nth(1);
    await first.getByRole("button",{name:"Fixture · REQ-001",exact:true}).first().click();
    assert.match(await first.locator(".tx-detail").innerText(),/Incoming/);
    const destination=first.locator(".tx-detail").getByRole("link",{name:"Open documentation"});
    assert.equal(await destination.getAttribute("href"),"../index.html#REQ-001");
    await first.getByLabel("Search",{exact:true}).fill("not found");
    assert.match(await first.locator(".tx-output").innerText(),/0 matching artifacts/);
    assert.match(await second.locator(".tx-output").innerText(),/1 matching artifacts/);
    await first.getByRole("button",{name:"Reset filters"}).click();
    for(const view of ["cards","tree","relationships","matrix","findings","paths","table"]) {
      await first.getByLabel("View",{exact:true}).selectOption(view);
      assert.match(await first.locator(".tx-output").innerText(),/3 matching artifacts/);
    }
    await first.getByLabel("View",{exact:true}).selectOption("paths");
    await first.getByLabel("Family",{exact:true}).selectOption("REQ");
    await first.getByLabel("Target family",{exact:true}).selectOption("TC");
    await first.getByLabel("Direction",{exact:true}).selectOption("backward");
    await first.getByLabel("Relationship",{exact:true}).selectOption("verifies");
    assert.match(await first.locator(".tx-output").innerText(),/Coverage: 1\/1 \(100.00%\)/);
    assert.match(await first.locator(".tx-output").innerText(),/backward/);
    await first.getByLabel("View",{exact:true}).selectOption("matrix");
    await first.getByRole("button",{name:"Fixture · REQ-001 to Fixture · TC-001",exact:true}).click();
    assert.match(await first.locator(".tx-detail").innerText(),/Fixture · TC-001/);
    // Non-adjacent targets must use the same selected depth in findings and paths.
    await first.getByRole("button",{name:"Reset filters"}).click();
    await first.getByLabel("Family",{exact:true}).selectOption("TC");
    await first.getByLabel("Target family",{exact:true}).selectOption("SYS");
    await first.getByLabel("View",{exact:true}).selectOption("findings");
    const uncovered=first.locator(".tx-output").getByRole("button",{name:"Fixture · TC-001",exact:true});
    assert.equal(await uncovered.count(),1);
    await first.getByLabel("Max depth (0 = unlimited)",{exact:true}).fill("2");
    await first.getByLabel("Max depth (0 = unlimited)",{exact:true}).press("Tab");
    assert.equal(await uncovered.count(),0);
    await first.getByLabel("View",{exact:true}).selectOption("paths");
    assert.match(await first.locator(".tx-output").innerText(),/Coverage: 1\/1 \(100.00%\)/);
    assert.deepEqual(errors,[]);
    assert.deepEqual(remote,[]);
  } finally { await browser.close(); }
})().catch(error => {console.error(error);process.exit(1);});
