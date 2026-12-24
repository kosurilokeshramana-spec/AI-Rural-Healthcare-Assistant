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
const careKind = document.querySelector("#care-kind");
const carePlace = document.querySelector("#care-place");
const mapResult = document.querySelector("#map-result");
const mapLink = document.querySelector("#map-link");
const mapMessage = mapResult.querySelector("span");

careSearch.addEventListener("submit", (event) => {
  event.preventDefault();

  const place = carePlace.value.trim();
  if (!place) {
    carePlace.focus();
    return;
  }

  const service = careKind.value;
  const isHospitalSearch = service === "hospitals";
  const query = `${service} near ${place}`;
  mapLink.href = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}`;
  mapMessage.textContent = isHospitalSearch
    ? "Choose a hospital listing and use its Call option if a phone number is available."
    : "Review the listing details and call ahead before travelling.";
  mapLink.firstChild.textContent = isHospitalSearch
    ? "Open nearby hospital listings in Google Maps "
    : "Open nearby clinics and health centres in Google Maps ";
  mapResult.hidden = false;
  mapLink.focus();
});

document.querySelector("#current-year").textContent = String(new Date().getFullYear());


const appointmentForm = document.querySelector("#appointment-form");
if (appointmentForm) {
  const appointmentDate = document.querySelector("#appointment-date");
  const today = new Date();
  const localToday = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  appointmentDate.min = localToday;

  appointmentForm.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!appointmentForm.reportValidity()) return;

    const hospital = document.querySelector("#appointment-hospital").value;
    const hospitalNumber = document.querySelector("#hospital-whatsapp").value.replace(/\D/g, "");
    const patientName = document.querySelector("#patient-name").value.trim();
    const patientMobile = document.querySelector("#patient-mobile").value.trim();
    const department = document.querySelector("#appointment-department").value.trim();
    const date = appointmentDate.value;
    const time = document.querySelector("#appointment-time").value;
    const extra = document.querySelector("#appointment-message").value.trim();

    if (hospitalNumber.length < 10 || hospitalNumber.length > 15) {
      document.querySelector("#appointment-status").textContent = "Enter the hospital's full WhatsApp number, including country code (10–15 digits).";
      document.querySelector("#hospital-whatsapp").focus();
      return;
    }

    const message = [
      "Sahaaya appointment request",
      "Hospital: " + hospital,
      "Patient: " + patientName,
      "Patient mobile: " + patientMobile,
      "Department: " + department,
      "Preferred date: " + date,
      "Preferred time: " + time,
      extra ? "Additional message: " + extra : ""
    ].filter(Boolean).join("\n");
    document.querySelector("#appointment-status").textContent = "WhatsApp is opening. Review the details and press Send to deliver your request.";
    window.location.href = "https://wa.me/" + hospitalNumber + "?text=" + encodeURIComponent(message);
  });
}


/* Quick access: search nearby care using the browser's location permission. */
const locationButton = document.querySelector("#use-my-location");
if (locationButton) {
  locationButton.addEventListener("click", () => {
    if (!("geolocation" in navigator)) {
      mapMessage.textContent = "Location is not available in this browser. Enter your town or PIN code instead.";
      mapResult.hidden = false;
      return;
    }

    locationButton.disabled = true;
    locationButton.textContent = "Finding location…";
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords;
        const service = careKind.value;
        const query = `${service} near ${latitude},${longitude}`;
        mapLink.href = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}`;
        mapMessage.textContent = "Nearby results are based on your device location. Google Maps will show available listings; check details before travelling.";
        mapLink.textContent = "Open nearby results in Google Maps ↗";
        mapResult.hidden = false;
        locationButton.disabled = false;
        locationButton.textContent = "Use my location";
        mapLink.focus();
      },
      () => {
        mapMessage.textContent = "We couldn't access your location. Allow location permission or enter your town, village, or PIN code instead.";
        mapResult.hidden = false;
        locationButton.disabled = false;
        locationButton.textContent = "Use my location";
      },
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 60000 }
    );
  });
}


// Simple demo sign-in: session-only greeting, not identity verification or secure authentication.
const quickLoginForm = document.querySelector("#quick-login-form");
const loginWelcome = document.querySelector("#login-welcome");
const loginStatus = document.querySelector("#login-status");
const loginNameInput = document.querySelector("#login-name");
const loginMobileInput = document.querySelector("#login-mobile");
function showDemoLogin() {
  const savedName = sessionStorage.getItem("sahaayaDemoName");
  if (!savedName) return;
  quickLoginForm.hidden = true;
  loginWelcome.hidden = false;
  document.querySelector("#login-welcome-title").textContent = "Welcome, " + savedName;
}
if (quickLoginForm) {
  try { showDemoLogin(); } catch (_) {
    loginStatus.textContent = "Session storage is unavailable in this browser. You can still use Sahaaya without signing in.";
  }
  quickLoginForm.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!quickLoginForm.reportValidity()) return;
    const name = loginNameInput.value.trim();
    const mobile = loginMobileInput.value.replace(/[^0-9]/g, "");
    if (name.length < 2 || mobile.length < 10 || mobile.length > 15) {
      loginStatus.textContent = "Enter a valid name and mobile number.";
      return;
    }
    try {
      sessionStorage.setItem("sahaayaDemoName", name);
      showDemoLogin();
    } catch (_) {
      loginStatus.textContent = "This browser does not allow session storage. You can continue using the website without signing in.";
    }
  });
  document.querySelector("#login-logout").addEventListener("click", () => {
    try { sessionStorage.removeItem("sahaayaDemoName"); } catch (_) {}
    quickLoginForm.reset();
    quickLoginForm.hidden = false;
    loginWelcome.hidden = true;
    loginStatus.textContent = "You have signed out of this browser session.";
  });
}
