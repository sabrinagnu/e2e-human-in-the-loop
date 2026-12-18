// A tiny app that lives inside the browser, so the examples run without a server.
// Playwright answers every request to http://app.test with context.route.
// Its data is saved in a file that lasts the whole run and is shared by every test and worker,
// like the database of a real test environment. Playwright empties test-results/ on each run.
const fs = require("fs");
const path = require("path");

const APP = "http://app.test";
// The fake app's password. For a real app, read it from an environment variable.
const PASSWORD = "not-a-real-password";
const DATA_FILE = path.resolve("test-results", "fake-app-data.json");

// Workers run in parallel, so every change takes a lock first, as a real database would.
function withData(change) {
  fs.mkdirSync(path.dirname(DATA_FILE), { recursive: true });
  const lock = `${DATA_FILE}.lock`;
  const deadline = Date.now() + 5_000;
  for (;;) {
    try {
      fs.mkdirSync(lock);
      break;
    } catch (error) {
      if (error.code !== "EEXIST" || Date.now() > deadline) throw error;
      Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 10);
    }
  }
  try {
    const customers = new Set(fs.existsSync(DATA_FILE) ? JSON.parse(fs.readFileSync(DATA_FILE, "utf8")) : []);
    const result = change(customers);
    fs.writeFileSync(`${DATA_FILE}.tmp`, JSON.stringify([...customers]));
    fs.renameSync(`${DATA_FILE}.tmp`, DATA_FILE);
    return result;
  } finally {
    fs.rmdirSync(lock);
  }
}

const html = (title, body) => `<!doctype html><html><head><title>${title}</title></head>
<body style="font: 18px system-ui; margin: 40px"><h1>${title}</h1>${body}</body></html>`;
const escape = (text) => text.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
const alert = (text) => (text ? `<p role="alert" style="color: #b91c1c">${escape(text)}</p>` : "");

function loginPage(error) {
  return html("Log in", `${alert(error)}
<form method="post" action="/login">
  <label>Username <input name="user"></label><br><br>
  <label>Password <input name="password" type="password"></label><br><br>
  <button>Log in</button>
</form>`);
}

function customersPage(customers, error) {
  const rows = [...customers]
    .map((name) => `<li>${escape(name)}
      <form method="post" action="/customers/delete" style="display: inline">
        <input type="hidden" name="name" value="${escape(name)}">
        <button aria-label="Delete ${escape(name)}">Delete</button>
      </form></li>`)
    .join("");
  return html("Customers", `${alert(error)}
<form method="post" action="/customers">
  <label>Name <input name="name"></label> <button>Create</button>
</form>
<ul aria-label="Customers">${rows}</ul>`);
}

const page = (body, headers = {}) => ({ status: 200, contentType: "text/html", body, headers });
const redirect = (location, headers = {}) => ({ status: 303, headers: { location, ...headers } });

async function serveFakeApp(context) {
  await context.route(`${APP}/**`, async (route) => {
    const request = route.request();
    const { pathname } = new URL(request.url());
    const form = new URLSearchParams(request.postData() || "");
    const loggedIn = /(^|;\s*)session=tester(;|$)/.test((await request.allHeaders()).cookie || "");
    const post = request.method() === "POST";

    if (pathname === "/login" && post) {
      if (form.get("user") === "tester" && form.get("password") === PASSWORD) {
        return route.fulfill(redirect("/customers", { "set-cookie": "session=tester; Path=/" }));
      }
      return route.fulfill(page(loginPage("Wrong user or password")));
    }
    if (!loggedIn) {
      return route.fulfill(pathname === "/login" ? page(loginPage()) : redirect("/login"));
    }
    if (pathname === "/customers" && post) {
      const name = (form.get("name") || "").trim();
      const response = withData((customers) => {
        if (customers.has(name)) return page(customersPage(customers, `A customer named "${name}" already exists`));
        customers.add(name);
        return redirect("/customers");
      });
      return route.fulfill(response);
    }
    if (pathname === "/customers/delete" && post) {
      withData((customers) => customers.delete(form.get("name")));
      return route.fulfill(redirect("/customers"));
    }
    return route.fulfill(page(withData((customers) => customersPage(customers))));
  });
}

module.exports = { APP, PASSWORD, serveFakeApp };
