"use strict";

const symptomForm = document.querySelector("#symptom-form");
const guidanceResult = document.querySelector("#guidance-result");
const resultTitle = document.querySelector("#result-title");
const resultMessage = document.querySelector("#result-message");
const resetCheck = document.querySelector("#reset-check");

symptomForm.addEventListener("submit", (event) => {
  event.preventDefault();

  const hasWarningSign = symptomForm.querySelector('input[name="warning"]:checked') !== null;
  guidanceResult.classList.toggle("is-urgent", hasWarningSign);
  resultTitle.textContent = hasWarningSign
    ? "Get urgent help now"
    : "Connect with a health professional";
  resultMessage.textContent = hasWarningSign
    ? "Call your local emergency number now, or ask someone nearby to call. Stay with the person if it is safe and follow the emergency dispatcher's instructions."
    : "This check cannot rule out a serious problem. Contact a qualified health worker or clinic for advice. If the person seems seriously unwell or symptoms worsen, seek urgent help.";
  guidanceResult.hidden = false;
  resetCheck.hidden = false;
  guidanceResult.scrollIntoView({ block: "nearest", behavior: "smooth" });
});

resetCheck.addEventListener("click", () => {
  symptomForm.reset();
  guidanceResult.hidden = true;
  resetCheck.hidden = true;
  symptomForm.querySelector("button[type='submit']").focus();
});

const careSearch = document.querySelector("#care-search");
const carePlace = document.querySelector("#care-place");
const mapResult = document.querySelector("#map-result");
const mapLink = document.querySelector("#map-link");

careSearch.addEventListener("submit", (event) => {
  event.preventDefault();

  const place = carePlace.value.trim();
  if (!place) {
    carePlace.focus();
    return;
  }

  const query = `health clinics and health centres near ${place}`;
  mapLink.href = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}`;
  mapResult.hidden = false;
  mapLink.focus();
});

document.querySelector("#current-year").textContent = String(new Date().getFullYear());
