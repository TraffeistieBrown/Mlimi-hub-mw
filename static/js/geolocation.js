/* Device location, only ever requested after an explicit tap/click.
 *
 * Buttons carry the class `js-device-location` and configure behaviour
 * with data attributes:
 *   data-weather-refresh="URL?"
 *       Weather pages/dashboard: after permission is granted, weather
 *       is fetched from the JSON endpoint and updated in place
 *       automatically (no reload, no second tap). Full-page redirect
 *       to the same URL is only a fallback if the fetch fails.
 *   data-redirect-prefix="URL?"
 *       Legacy behaviour: navigate to "<prefix>lat=..&lon=..".
 *   data-lat-input / data-lon-input / data-accuracy-input
 *       IDs of hidden inputs to fill (scanner/profile forms). Optional.
 *   data-status      ID of an element for status messages. Optional.
 *   data-clear       Selector of a "remove location" control.
 *
 * There is deliberately no code path that requests location on page
 * load, and no manual coordinate entry anywhere in the UI.
 */
(function () {
  'use strict';

  function setStatus(el, message) {
    if (el) el.textContent = message;
  }

  function setText(id, value) {
    var el = document.getElementById(id);
    if (el && value !== undefined && value !== null) el.textContent = value;
  }

  function buildDaily(container, daily) {
    if (!container || !daily || !daily.length) return;
    var limit = parseInt(container.dataset.limit || '7', 10);
    var strip = container.dataset.variant === 'strip';
    container.innerHTML = '';
    daily.slice(0, limit).forEach(function (day) {
      var col = document.createElement('div');
      col.className = container.dataset.cardClass || 'col-6 col-lg-3';
      var rain = (day.precipitation_probability === null || day.precipitation_probability === undefined) ? '—' : day.precipitation_probability;
      if (strip) {
        col.innerHTML = '<div class="border rounded-3 py-2 px-1 h-100">' +
          '<div class="small fw-semibold"></div>' +
          '<div class="fs-5" aria-hidden="true"><i class="bi ' + day.icon + '"></i></div>' +
          '<div class="small temp-range"></div>' +
          '<div class="small text-muted rain-line"></div></div>';
        col.querySelector('.fw-semibold').textContent = day.date;
        col.querySelector('.temp-range').textContent = day.temperature_min + '°C – ' + day.temperature_max + '°C';
        col.querySelector('.rain-line').textContent = 'Rain chance: ' + rain + '%';
      } else {
        col.innerHTML = '<div class="feature-card h-100 text-center">' +
          '<div class="fw-semibold"></div>' +
          '<div class="fs-3 my-1" aria-hidden="true"><i class="bi ' + day.icon + '"></i></div>' +
          '<div class="condition"></div>' +
          '<div class="text-muted small mt-1"><span class="temp-range"></span><br><span class="rain-line"></span></div></div>';
        col.querySelector('.fw-semibold').textContent = day.date;
        col.querySelector('.condition').textContent = day.label || '';
        col.querySelector('.temp-range').textContent = day.temperature_min + '°C – ' + day.temperature_max + '°C';
        col.querySelector('.rain-line').textContent = 'Rain chance: ' + rain + '% · ' + (day.precipitation_sum === null || day.precipitation_sum === undefined ? '—' : day.precipitation_sum) + ' mm';
      }
      container.appendChild(col);
    });
  }

  function applyWeather(data) {
    var hasWeatherCard = !!document.getElementById('weather-temp');
    var current = data.current || {};
    setText('weather-temp', current.temperature !== null && current.temperature !== undefined ? current.temperature + '°C' : undefined);
    setText('weather-label', current.label);
    setText('weather-humidity', current.humidity);
    setText('weather-wind', current.wind_speed);
    var icon = document.getElementById('weather-icon');
    if (icon) icon.className = 'bi ' + (current.icon || 'bi-cloud');
    var feelsLike = document.getElementById('weather-feels-like');
    if (feelsLike && current.feels_like !== null && current.feels_like !== undefined) feelsLike.textContent = current.feels_like;
    buildDaily(document.getElementById('weather-daily'), data.daily);
    var tips = document.getElementById('weather-tips');
    if (tips && data.tips) {
      tips.innerHTML = '';
      data.tips.forEach(function (tip) {
        var li = document.createElement('li');
        li.textContent = tip;
        tips.appendChild(li);
      });
    }
    var note = document.getElementById('weather-location-note');
    if (note && data.location_source === 'device') {
      note.textContent = (document.documentElement.lang || 'en').slice(0, 2) === 'ny'
        ? 'Tikuwonetsa nyengo ya malo a chipangizo chanu.'
        : 'Showing weather for your device location.';
    }
    return hasWeatherCard;
  }

  function refreshWeather(prefix, latitude, longitude, button, messages) {
    var status = document.getElementById(button.dataset.status || '');
    var fallbackUrl = prefix + 'lat=' + encodeURIComponent(latitude) + '&lon=' + encodeURIComponent(longitude) + '&source=device';
    fetch(fallbackUrl + '&format=json', { headers: { 'Accept': 'application/json', 'X-Requested-With': 'XMLHttpRequest' } })
      .then(function (response) {
        if (!response.ok) throw new Error('weather refresh failed');
        return response.json();
      })
      .then(function (data) {
        if (!applyWeather(data)) {
          // Page was rendered without weather cards (the initial weather
          // fetch failed): let the server render this location instead of
          // trying to update cards that are not in the DOM.
          window.location.href = fallbackUrl;
          return;
        }
        setStatus(status, messages.updated);
      })
      .catch(function () {
        window.location.href = fallbackUrl;
      });
  }

  function requestLocation(button) {
    var lang = (document.documentElement.lang || 'en').slice(0, 2);
    var status = document.getElementById(button.dataset.status || '');
    var ny = lang === 'ny';
    var messages = {
      asking: ny ? 'Tikufuna malo anu kuchokera pa chipangizo chanu…' : 'Asking your device for its location…',
      unsupported: ny ? 'Chipangizo chanu sichingapeze malo. Pitilizani popanda malo.' : 'This device cannot provide a location. You can continue without one.',
      denied: ny ? 'Malo sakuloletsedwa. Mutha kupitilira popanda malo.' : 'Location permission was not given. You can continue without a location.',
      unavailable: ny ? 'Malo sakupezeka pano. Mutha kupitilira popanda malo.' : 'Location is currently unavailable. You can continue without a location.',
      timeout: ny ? 'Kupeza malo kwatenga nthawi yayitali. Mutha kupitilira popanda malo.' : 'Finding your location took too long. You can continue without a location.',
      saved: ny ? 'Malo apezeka. Adzasungidwa ndi scan yanu.' : 'Location found. It will be saved with your scan.',
      updated: ny ? 'Nyengo yasinthidwa pamalo anu.' : 'Weather updated for your location.',
      removed: ny ? 'Malo achotsedwa. Scan yanu idzasungidwa popanda malo.' : 'Location removed. Your scan will be saved without a location.'
    };

    if (!('geolocation' in navigator)) {
      setStatus(status, messages.unsupported);
      return;
    }
    setStatus(status, messages.asking);
    navigator.geolocation.getCurrentPosition(
      function (position) {
        var lat = position.coords.latitude;
        var lon = position.coords.longitude;
        var accuracy = position.coords.accuracy;
        if (button.dataset.weatherRefresh) {
          refreshWeather(button.dataset.weatherRefresh, lat, lon, button, messages);
          return;
        }
        var prefix = button.dataset.redirectPrefix;
        if (prefix) {
          window.location.href = prefix + 'lat=' + encodeURIComponent(lat) +
            '&lon=' + encodeURIComponent(lon) + '&source=device';
          return;
        }
        ['latInput', 'lonInput', 'accuracyInput'].forEach(function (key) {
          var input = document.getElementById(button.dataset[key] || '');
          if (!input) return;
          input.value = key === 'accuracyInput' ? Math.round(accuracy || 0) :
            (key === 'latInput' ? lat : lon);
        });
        setStatus(status, messages.saved);
        var clearButton = button.dataset.clear ? document.querySelector(button.dataset.clear) : null;
        if (clearButton) clearButton.classList.remove('d-none');
      },
      function (error) {
        var message = messages.unavailable;
        if (error && error.code === error.PERMISSION_DENIED) message = messages.denied;
        if (error && error.code === error.TIMEOUT) message = messages.timeout;
        setStatus(status, message);
      },
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 }
    );
  }

  document.addEventListener('click', function (event) {
    var button = event.target.closest('.js-device-location');
    if (button) {
      event.preventDefault();
      requestLocation(button);
      return;
    }
    var clearButton = event.target.closest('.js-clear-location');
    if (clearButton) {
      event.preventDefault();
      var lat = document.getElementById(clearButton.dataset.latInput || '');
      var lon = document.getElementById(clearButton.dataset.lonInput || '');
      var accuracy = document.getElementById(clearButton.dataset.accuracyInput || '');
      if (lat) lat.value = '';
      if (lon) lon.value = '';
      if (accuracy) accuracy.value = '';
      var status = document.getElementById(clearButton.dataset.status || '');
      var ny = (document.documentElement.lang || 'en').slice(0, 2) === 'ny';
      setStatus(status, ny ? 'Malo achotsedwa. Scan yanu idzasungidwa popanda malo.' : 'Location removed. Your scan will be saved without a location.');
      clearButton.classList.add('d-none');
    }
  });
})();
