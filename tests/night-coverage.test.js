// Run with node --test tests/night-coverage.test.js after installing the React dependencies in tests/README.md.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const vm = require('node:vm');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');

// Load the shipped app without mounting the desktop shell.
const app = { React, window: { claude: { hot: { ready() {} } } } };
vm.runInNewContext(readFileSync(require.resolve('../src/app.js'), 'utf8'), app);

function tripWith(stays, days = 4) {
  return app.normalize({
    depart: '2099-11-12',
    stops: [{ name: 'Kyoto', lat: 35, lon: 135, kind: 'stay' }],
    itinerary: Array.from({ length: days }, () => ({ stop: 0, blocks: [] })),
    stays: stays.map(([start, end, code], i) => ({
      name: 'Hotel ' + i, checkin: '2099-11-' + start, checkout: '2099-11-' + end, code
    }))
  });
}

test('a second hotel on night two cannot hide a missing third night', () => {
  const trip = tripWith([[12, 14], [13, 14]]);
  const issues = app.healthCheck(trip);
  assert.ok(issues.some(i => i.id === 'dbl'));
  assert.equal(issues.find(i => i.id === 'nights')?.detail, '2 of 3 nights are covered.');
});

test('Where to Stay and the booking summary show distinct nights', () => {
  const trip = tripWith([[12, 14], [13, 14, 'ABC']]);
  const render = component => renderToStaticMarkup(React.createElement(component, { trip }));
  assert.ok(render(app.StaysTab).includes('2 of 3 nights covered'));
  assert.ok(render(app.BookStat).includes('2/3 planned · 1 booked'));
});

test('a booked night counts once even when two confirmations overlap an unbooked stay', () => {
  const trip = tripWith([[12, 15], [13, 14, 'ABC'], [13, 14, 'DEF']]);
  const before = JSON.stringify(trip);
  const b = app.bookStat(trip);
  assert.deepEqual([b.covered, b.conf], [3, 1]);
  assert.equal(JSON.stringify(trip), before);
});

test('stays are clipped to trip nights, including stays entirely outside the trip', () => {
  const b = app.bookStat(tripWith([[10, 13, 'ABC'], [14, 17], [17, 18, 'DEF']]));
  assert.deepEqual([b.covered, b.conf], [2, 1]);
});

test('adjacent stays cover the trip with checkout excluded', () => {
  const trip = tripWith([[12, 14, 'ABC'], [14, 15]]);
  const b = app.bookStat(trip);
  assert.deepEqual([b.need, b.covered, b.conf], [3, 3, 2]);
  assert.ok(!app.healthCheck(trip).some(i => i.id === 'nights' || i.id === 'dbl'));
});

test('a day trip needs no overnight stay', () => {
  const b = app.bookStat(tripWith([[12, 13, 'ABC']], 1));
  assert.deepEqual([b.need, b.covered, b.conf], [0, 0, 0]);
});
