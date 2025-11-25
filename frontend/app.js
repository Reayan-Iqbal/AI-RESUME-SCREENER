const form = document.getElementById("screenForm");
const results = document.getElementById("results");

form.addEventListener("submit", async (e) => {
	e.preventDefault();
	results.textContent = "Analyzing...";

	const resumeInput = document.getElementById("resume");
	const jd = document.getElementById("jd").value;
	const useSemantic = document.getElementById("use_semantic").checked;

	if (!resumeInput.files.length) {
		results.textContent = "Please select a resume file.";
		return;
	}

	const formData = new FormData();
	formData.append("resume", resumeInput.files[0]);
	formData.append("job_description", jd);
	formData.append("use_semantic", useSemantic ? "true" : "false");

	try {
		const resp = await fetch("http://localhost:8000/screen", {
			method: "POST",
			body: formData,
		});

		if (!resp.ok) {
			const err = await resp.json();
			results.textContent = `Error: ${err.detail || resp.statusText}`;
			return;
		}

		const json = await resp.json();
		displayResult(json);
	} catch (err) {
		results.textContent = "Request failed: " + err;
	}
});

function displayResult(data) {
	let out = "";
	out += `Score: ${data.score}\n\n`;
	out += "Matched skills:\n";
	out +=
		(data.matched_skills.length ? data.matched_skills.join(", ") : "None") +
		"\n\n";
	out += "Missing skills:\n";
	out +=
		(data.missing_skills.length ? data.missing_skills.join(", ") : "None") +
		"\n\n";
	out += "Strength sentences:\n";
	out +=
		(data.strengths.length ? data.strengths.join("\n- ") : "None") + "\n\n";
	out += "Suggestions:\n";
	out +=
		(data.suggestions.length ? data.suggestions.join("\n") : "None") + "\n";

	results.textContent = out;
}
