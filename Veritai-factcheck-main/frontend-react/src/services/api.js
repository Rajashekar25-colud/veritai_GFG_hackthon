const BASE_URL = "";

export const API = {
  async _post(path, body) {
    try {
      const r = await fetch(BASE_URL + path, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!r.ok) {
        const errorData = await r.json().catch(() => ({}));
        throw new Error(errorData.message || errorData.detail || `HTTP ${r.status}`);
      }
      return r.json();
    } catch (e) {
      throw new Error(`Connection failed: ${e.message}`);
    }
  },

  async verifyText(text, { onStep, onProgress, onResult, onError }) {
    try {
      const resp = await fetch(BASE_URL + "/api/verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });

      if (!resp.ok) {
        const errorData = await resp.json().catch(() => ({}));
        throw new Error(errorData.message || errorData.detail || `HTTP ${resp.status}`);
      }

      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let urlSafety = null;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop();

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            try {
              const data = JSON.parse(line.substring(6));
              if (data.type === "step") onStep(data);
              else if (data.type === "progress") onProgress(data);
              else if (data.type === "url_safety") {
                urlSafety = data.data;
              }
              else if (data.type === "result") {
                const result = data.data;
                if (urlSafety) result.url_safety = urlSafety;
                onResult(result);
              }
              else if (data.type === "error") onError(data.message);
            } catch (e) { console.error("Parse error in stream:", e); }
          }
        }
      }
    } catch (e) {
      onError(e.message === "Failed to fetch" ? "Network error: Backend unreachable" : e.message);
    }
  },

  async detectAI(text) {
    return this._post("/api/detect-ai/text", { text });
  },

  async detectDeepfake(file) {
    const form = new FormData();
    form.append("file", file);
    try {
      const r = await fetch(BASE_URL + "/api/detect-deepfake/analyze", {
        method: "POST",
        body: form,
      });
      if (!r.ok) {
        const d = await r.json().catch(()=>({}));
        throw new Error(d.message || d.detail || `HTTP ${r.status}`);
      }
      const json = await r.json();
      console.log("[DEEPFAKE] Backend response:", json);
      
      // Validate required fields are present
      try {
        if (!json.verdict) json.verdict = "inconclusive";
        if (!json.verdict_label) json.verdict_label = "Analysis Inconclusive"; 
        if (typeof json.gan_artifact_score !== "number") json.gan_artifact_score = 0;
        if (typeof json.face_manipulation_probability !== "number") json.face_manipulation_probability = 0;
        if (typeof json.ai_generation_probability !== "number") json.ai_generation_probability = 50;
        if (!json.image_type) json.image_type = "unknown";
        if (!Array.isArray(json.key_evidence)) json.key_evidence = [];
        if (!json.reasoning) json.reasoning = "No analysis details available";
        console.log("[DEEPFAKE] Validated response:", json);
      } catch (e) {
        console.error("[DEEPFAKE] Validation error:", e);
      }
      return json;
    } catch (e) {
      console.error("[DEEPFAKE] Network/parse error:", e);
      throw new Error(`Network error: ${e.message}`);
    }
  },

  async compareArticles(text1, text2) {
    try {
      const response = await fetch(BASE_URL + "/api/compare", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text1, text2 })
      });
      
      if (!response.ok) {
        const err = await response.json().catch(() => ({}));
        throw new Error(err.detail || err.error || `HTTP ${response.status}`);
      }
      
      const data = await response.json();
      console.log("[DEBUG compare frontend received]:", data);
      return data;
      
    } catch (e) {
      console.error("[ERROR compareArticles]:", e);
      throw new Error(`Comparison failed: ${e.message}`);
    }
  },

  async login(email, password) {
    return this._post("/api/auth/login", { email, password });
  },

  async register(email, password, full_name) {
    return this._post("/api/auth/register", { email, password, full_name });
  },

  async getHistory(userId) {
    try {
      const resp = await fetch(`${BASE_URL}/api/history/${userId}`);
      if (!resp.ok) throw new Error("Failed to fetch history");
      return resp.json();
    } catch (e) {
      throw new Error(`History unavailable: ${e.message}`);
    }
  },

  async saveHistory(userId, data) {
    return this._post(`/api/history/${userId}`, data);
  },

  async deleteHistory(id) {
    try {
      const resp = await fetch(`${BASE_URL}/api/history/${id}`, { method: 'DELETE' });
      if (!resp.ok) throw new Error("Failed to delete history");
      return resp.json();
    } catch (e) {
      throw new Error(`Delete failed: ${e.message}`);
    }
  }
};
