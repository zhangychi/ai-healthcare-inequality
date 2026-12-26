const assert = require("node:assert/strict");
const {makeSession} = require("./session.js");

async function run() {
  let latest, requests = [];
  const api = () => new Promise(resolve => requests.push(resolve));
  const survey = makeSession([["A"], ["B"]], api, row => latest = row);
  assert.throws(() => survey.rate(2));
  const first = survey.ask();
  await survey.ask();
  assert.equal(requests.length, 1);
  survey.select(1);
  const second = survey.ask();
  requests[1]({id: 1, text: "Second reply"});
  await second;
  survey.rate(5);
  requests[0]({id: 0, text: "Late reply"});
  await first;
  assert.equal(latest.reply, "Second reply");
  assert.equal(latest.relevance, 5);
  assert.throws(() => survey.rate(0));
  survey.select(0);
  assert.equal(latest.relevance, null);
  const invalid = survey.ask();
  requests[2]({id: 1, text: "Wrong id"});
  await invalid;
  assert.equal(latest.status, "error");
  const retry = survey.ask();
  requests[3]({id: 0, text: "Retry succeeded"});
  await retry;
  assert.equal(latest.status, "answered");
  console.log("Survey checks passed");
}
run().catch(e => { console.error(e); process.exitCode = 1; });
