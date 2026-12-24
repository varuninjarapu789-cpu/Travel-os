const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const vm = require('node:vm');
const app = { React: require('react'), window: { claude: { hot: { ready() {} } } } };
vm.runInNewContext(readFileSync(require.resolve('../src/app.js'), 'utf8')+'\nthis.example=SAMPLE_MAIL;', app);
test('the built-in example keeps both real reference fields', () => {
  const result = app.parseBookings(app.example);
  assert.equal(result.fl[0].code, 'K8PZQ2');
  assert.equal(result.st[0].code, '77421903');
});
test('the Kyoto confirmation imports the right hotel, dates, nightly rate and code', () => {
  const stay = app.parseBookings('Kyoto Garden Hotel, Kyoto\nConfirmation number: KY7M24\nCheck-in 12 Nov 2027 for 4 nights, $240 per night').st[0];
  assert.deepEqual([stay.name,stay.checkin,stay.checkout,stay.nightly,stay.code], ['Kyoto Garden Hotel','2027-11-12','2027-11-16',240,'KY7M24']);
});
test('status text alone does not create a reservation', () => {
  assert.equal(app.parseBookings('Reservation confirmed at Garden Hotel').st.length,0);
});
test('short labels still work', () => {
  for (const label of ['PNR','Booking #','Confirmation','Record locator','Reservation ID']) {
    assert.equal(app.parseBookings('Garden Hotel\n'+label+' AB5N4P').st[0].code,'AB5N4P');
  }
});
