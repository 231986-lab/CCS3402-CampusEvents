import assert from "node:assert/strict";
import {randomUUID} from "node:crypto";
const base="http://127.0.0.1:8765", raw=fetch;
let cookies;
globalThis.fetch=async (url,opts)=>{
 const res=await raw(base+url,{...opts,headers:{...opts.headers,Cookie:Object.entries(cookies).map(([k,v])=>k+"="+v).join("; ")}});
 for(const line of res.headers.getSetCookie()){
 const [k,v]=line.split(";")[0].split("=");cookies[k]=v;}
 return res;
}
const code=await (await raw(base+"/campus-api.js")).text();
async function user(i){
 const jar={};cookies=jar;
 const {api}=await import("data:text/javascript;base64,"+Buffer.from(code).toString("base64")+"#"+i);
 const username="u"+randomUUID().slice(0,8), password=randomUUID();
 await api("signup/","POST",{username,password1:password,password2:password});
 assert.equal((await api("login/","POST",{username,password})).role,"student");
 return (...args)=>{cookies=jar;return api(...args)};
}
let a=await user(1), b=await user(2);
assert.equal((await a("events/")).length,3);
console.log("PASS: two student sessions and three seeded events after two seed runs");
let event=(await a("events/?search=Python"))[0].id;
let path="registrations/", row=await a(path,"POST",{event});
await assert.rejects(b(path,"POST",{event}),e=>e.status===400 && e.message.includes("No seats"));
await assert.rejects(b(path+row.id+"/"),e=>e.status===404);
console.log("PASS: last seat booked, second student denied, private record hidden");
let detail=path+row.id+"/";
assert.equal((await a(detail,"PATCH",{note:"Updated"})).note,"Updated");
await a(detail,"DELETE");
let second=await b(path,"POST",{event});
assert.equal((await b("summary/")).registrations,1);
await b(path+second.id+"/","DELETE");
assert.equal((await b("events/"+event+"/")).booked,0);
console.log("PASS: edit, cancel, rebook, summary and cleanup");
