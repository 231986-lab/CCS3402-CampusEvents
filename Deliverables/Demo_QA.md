# Gatherly · Live demonstration and individual Q&A

## Setup before the timer
Run Gatherly/start.bat from an extracted copy. Use Python 3.12. Keep the console open. Open http://127.0.0.1:8000/ in a normal window and a private window. Use organizer in the first and student in the second, both with Gather!Demo27 on the seeded demo only. Use a clean seed and check six events and twenty active bookings. Use your real local time plus at least two days for the new activity. Keep the report open at pages 3, 11 and 13. Use the silent clip only as a backup.

## 00:00–02:00 · Sajit Abdoul · UI and problem
[Sign in as organizer. Point to the confirmed tile. Open Events and search for Git. Clear the filter.]
“Good morning. Our project is Gatherly. When an organizer collects names in a spreadsheet, students cannot tell whether the last place has already been taken. Our system lets both sides see the same number of available seats. Here are the upcoming activities. I can filter by category or search for a title, a room or a tag. The controls on this page depend on my account. I am using the organizer account, so I can also create and edit events.”
[Resize the browser to show the mobile layout, then return to desktop.]
“On a narrow screen the sidebar becomes a menu. The design comes from our frontend prototype. All the records shown here now come from Django. I will hand over to Yang to show how the system controls room capacity.”

## 02:00–04:30 · Yang Bochun · Database
[Show report p.3. Go to Venues. Create Research Room, South Wing, capacity 25. Change the capacity to 26 and read it back.]
“One venue can host many events. We store its location once. Each event has its own quota, so an organizer can reserve space for equipment. Students and events have a many-to-many relationship. The registration table stores the student, the event, the time and the booking status. A unique pair prevents two rows for the same student at one event.”
[New event: Project Clinic, Bring your ERD, Research Room, Workshop, a future day 10:00 to 11:00, Coding tag. Try capacity 30, then correct it to 20.]
“The first attempt exceeds the room limit. The server rejects it. This second attempt succeeds. The tag is stored through a separate junction table. If we schedule a second activity in the same room during this interval, the model rejects the overlap.”

## 04:30–07:30 · Xue Mengjie · Backend and integration
[Find Project Clinic, edit its capacity from 20 to 15. In the private window sign in as student. Search Project Clinic and register.]
“My part connects the interface to the database. The browser sends the event ID. Django identifies the student from the session, so the client cannot select a different owner. Before saving, the server checks the time, the remaining capacity and whether the student already has a booking. There are now fourteen places left.”
[In the organizer window open Reports and point to the new row. In the student window open Registrations, cancel and return to Events. Refresh the organizer report.]
“Cancelling changes the status. The original registration stays in the database, but it no longer takes a seat. The organizer now sees fifteen available places. I will rejoin using the same registration. If another student had taken the final seat, this request would fail.”
[Student reopens Registrations and clicks Rejoin. Show the row, then delete it and accept the confirmation.]
“Deleting removes the row. This completes the create, read, update and delete cycle. The browser shows only my own bookings. Kong will explain how we checked that restriction.”

## 07:30–10:00 · Kong Lingsen · Tests and cleanup
[Compare both registration screens. Show report pp.13–14 and Evidence/API_tests.txt. Show an organizer CSV download.]
“The student account cannot see another student's bookings. We also tested this at the API level. Reading, changing and deleting a different user's registration all returned 404. The server returned 403 for a student trying to create an event. The tests run in a separate database, so they do not remove our demonstration records.”
[Try to delete Research Room before removing Project Clinic. After the rejection, delete Project Clinic, then Research Room. Open Reports.]
“An event still refers to this room, so the server protects it. Once we remove the test event, the room can be deleted. The original six events remain. Our automated suite covers twenty-four cases. We also checked the browser workflow using two roles. The current database works for a local demonstration. A larger deployment would need load tests and stronger deployment settings.”

## 10:00–15:00 · Individual questions
- Sajit — Why validate twice? Browser checks give quick feedback. A direct API call can skip the form, so the server must check it again.
- Sajit — Where is the View? web/index.html hosts the app. web/app.js renders cards, forms and tables. The browser receives JSON.
- Yang — Why two junctions? The tag link only needs a unique pair. A registration also needs its own status and timestamp.
- Yang — What is N+1? Loading tags once per event adds repeated queries. Prefetch loads them together. Test 23 counts two queries for five events.
- Xue — Which file acts as Controller? campus/urls.py selects an events/views.py viewset. The serializer validates input and the ORM persists the record.
- Xue — Why not use raw SQL? We reuse relationships, constraints and migrations. Generated queries still need inspection, especially for reports.
- Xue — How is the last seat protected? SQLite IMMEDIATE transactions serialize writers before counting. Different users are not covered by the unique pair alone. We tested sequential requests, not a load race.
- Kong — What is the difference between 400, 403, 404 and 409? Invalid input, forbidden action, inaccessible or missing record, and conflicting references respectively.
- Kong — What about XSS? Dynamic text is escaped before HTML insertion and errors use textContent. These controls still need review when new fields are added.
- Kong — Why 21 confirmed in one screenshot? It was captured after a student rejoined. The original 20 are restored after deletion.
