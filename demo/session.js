/**
 * Illustrative survey controller with an injected asynchronous reply provider.
 * No network, persistent storage, free text or credentials. No study records.
 */
function makeSession(cases, provider, render) {
  let state;
  let version = 0;

  function select(id) {
    if (!Number.isInteger(id) || !cases[id]) throw new RangeError("Unknown case");
    version++;
    state = { source: "fictional", case_id: id, description: cases[id][0],
      reply: null, relevance: null, status: "ready" };
    render({ ...state });
  }

  async function ask() {
    if (!["ready", "error"].includes(state.status)) return;
    const current = ++version;
    state.status = "pending";
    render({ ...state });
    try {
      const result = await provider({ id: state.case_id, description: state.description });
      // A delayed response from a previous case cannot overwrite the current one.
      if (current !== version) return;
      if (result?.id !== state.case_id || typeof result.text !== "string" || !result.text.trim()) {
        throw new Error("Invalid reply");
      }
      state.reply = result.text;
      state.status = "answered";
    } catch {
      if (current !== version) return;
      state.status = "error";
    }
    render({ ...state });
  }

  function rate(score) {
    if (state.status !== "answered") throw new Error("Wait for a valid reply");
    if (score !== null && (!Number.isInteger(score) || score < 1 || score > 5)) {
      throw new RangeError("Rating must be 1 to 5");
    }
    state.relevance = score;
    render({ ...state });
  }

  select(0);
  return {select, ask, rate};
}

if (typeof module !== "undefined") module.exports = {makeSession};
