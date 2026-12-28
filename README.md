# CCS3402 · Member 3 · Campus Events API

Campus Event Registration and Management System. Confirm the framework and model names with the group before merging. The browser page is a developer console. Member 1 supplies the final UI. No credentials or local database are distributed.

## Windows 本地启动

1. 解压到普通文件夹，安装 Python 3.12（带 py 启动器），联网双击 start.bat。首次运行建立独立环境和空数据库。
2. 提示 Username 时创建管理员，Email 可留空。密码输入时不显示字符，输入两次。出现 Load example events 时按回车载入样例，或输入 n 跳过。已载入时可直接跳到第4步，使用窗口显示的活动编号。浏览器打开 http://127.0.0.1:8000/ ，输入账号密码点 Sign in。保持命令窗口打开。
3. 按 clubs → venues → events 的顺序，逐个选模块、点 Create。记录返回的 id，创建活动前用实际编号替换 club 和 venue。Read 可查看列表。
4. Sign out 后输入新用户名和强密码，点 Create student。重新输入密码，点 Sign in。选择 registrations，填实际 event 编号，点 Create。再次提交应返回 400。选择 summary 点 Read 查看统计。
5. 演示修改时选择 registrations，填报名记录 ID，正文改成 {"note":"Updated"}，点 Update 后 Read，最后 Delete。测试结束按 Ctrl+C 停止服务。
6. 自动测试在项目目录运行 .venv\Scripts\python.exe manage.py test -v2。TEST_RESULTS.txt 是开发环境的实际记录。不要提交 .localkey、数据库、虚拟环境或任何密码。

## Other platforms (Python 3.12)

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    export DJANGO_SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(48))')
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py seed_demo
    python manage.py test -v2
    python manage.py runserver 127.0.0.1:8000 --noreload

Local demonstration only. Without a stable environment key, restarting invalidates sessions. SQLite uses IMMEDIATE transactions for writes. If switching to PostgreSQL, change database settings and lock the event row inside the transaction before checking capacity. Retest concurrent bookings.

## Frontend contract

Serve UI on the same origin. Use trailing slashes. Send JSON, preserve cookies and pass X-CSRFToken on POST, PATCH and DELETE. GET /api/session/ returns username, role and csrf. Refresh the token from login and logout responses. See events/templates/console.html for working fetch calls. Render user text with textContent.

| Path under /api/ | Method | Body or result |
|---|---|---|
| signup/ | POST | username, password1, password2. Creates student only |
| login/ | POST | username, password |
| logout/ | POST | empty object |
| session/ | GET | username, role, csrf |
| summary/ | GET | catalog totals and visible registration count |
| clubs/ | CRUD | name |
| venues/ | CRUD | name |
| events/ | CRUD | title, club ID, venue ID, starts (ISO 8601 with offset), capacity. booked is read-only |
| registrations/ | CRUD | event ID and optional note. Only note is editable. Student comes from session |

CRUD means GET collection, POST collection, GET/PATCH/DELETE detail, e.g. /api/events/3/. Append ?search=Hall to a collection. Students can read the catalog and manage only their own registrations. Staff can edit the catalog and manage all registrations. Creation always uses the signed-in account. Codes 200/201/204 indicate success, 400 validation, 403 session/role/CSRF denial, 404 missing or invisible object, 409 protected reference or conflict. Remove dependent records first.

Member 2 should compare events/models.py and migrations with the agreed ERD before merging. Member 4 can rerun tests and add UI evidence. Each member should commit their own reviewed changes. Declare Django, Django REST framework and any additional libraries in the final report.

## Member 1 • JavaScript integration

Load a same-origin module using a script tag with type="module". Supply credentials from form inputs. Display caught errors via textContent. Read the role from session/ on page reload. The server enforces permissions independently of the UI.

```js
import {api} from "/campus-api.js";
async function book(username, password) {
  await api("login/", "POST", {username, password});
  const rows = await api("events/?search=Python");
  const event = rows.find(e => e.booked < e.capacity && Date.parse(e.starts) > Date.now());
  if (!event) throw new Error("No open event found");
  return api("registrations/", "POST", {event:event.id, note:"First visit"});
}
async function edit(id, note) {
  return api("registrations/" + id + "/", "PATCH", {note});
}
async function cancel(id) {
  return api("registrations/" + id + "/", "DELETE");
}
```

## Member 2 • Model agreement

Keep Django User (auth_user) as the account source. Club and Venue each have a 1:N relationship with Event. Registration is the junction between User and Event. Preserve the unique pairs (student, event) and (venue, starts). The second constraint blocks identical start times only. The system does not track end times. Do not apply two competing initial migrations to the same database.

## Member 4 • Handoff

Run python manage.py test -v2. Use a separate test database for the live demonstration. The Python Workshop sample holds one person. Register as student A, try student B, cancel A, then retry B. Save browser evidence against the final UI and update the report's view filenames.

Optional HTTP check (Node 24): on a disposable, freshly migrated database run seed_demo twice, start Django on 127.0.0.1:8765 and run node verify_demo.mjs. This creates two random student accounts. Never run against shared data.
