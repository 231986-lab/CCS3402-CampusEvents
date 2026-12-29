// Serve on the same origin. Import {api} from "/campus-api.js".
let csrf;
export async function api(path, method = "GET", body) {
  if (method !== "GET" && !csrf) await api("session/");
  const response = await fetch("/api/" + path, {
    method,
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrf || "" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (response.status === 204) return null;
  const data = await response
    .json()
    .catch(() => ({ detail: response.statusText }));
  if (!response.ok) {
    if (response.status === 403) csrf = undefined;
    throw Object.assign(new Error(data.detail || JSON.stringify(data)), {
      status: response.status,
      data,
    });
  }
  if (data.csrf) csrf = data.csrf;
  return data;
}
