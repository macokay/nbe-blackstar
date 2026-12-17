# Field report: six weeks on a live boiler

One NBE Black Star 1016 with a V7 controller, in a family home heated by it all winter. The integration has run against it since 0.0.9 in late October. This is what happened, what we learned, and what it is like to live with.

## October: getting the numbers in

The first weeks were about reading the controller reliably. Temperatures, burner power, oxygen and pumps came in quickly. The controller drops a poll now and then, so the integration keeps the last values until three polls in a row fail, instead of flipping everything to unavailable.

The open question was pellets. The display has a "Magasinindhold" figure and the controller has a consumption counter, but nothing tells you how much is left in the silo. The owner refills by hand, nine 16 kg bags at a time, and usually before it is completely empty. The boiler cannot see that.

## November: the counter is not quite kilograms

The first refill record was 144 kg, put in on 30 October right after a no-fuel alarm. The silo then ran dry on 9 November and again on 18 November, each time with 144 kg added in between. Over those cycles the counter rose by 192.4 and 196.7. So the counter runs about 1.35 units per kilogram actually fed. That comes from the auger calibration on the controller, not from the integration.

0.0.13 (19 November) turned that into a silo estimate:

- `Pellets left` and `Days left`, from the counter and a learned counter factor
- `Refill soon`, on below two days
- a `Refill amount` field and a `Register refill` button, plus `Calibrate silo level` for when the estimate drifts
- a decoded alarm: on in the no-fuel state (20), off while burning or on standby

The factor is learned from each no-fuel alarm, as long as the estimate agreed the silo was nearly empty. Days left uses the last 72 hours of burning.

Two things went wrong early. The refill button was pressed twice on 19 November, so one refill counted double and the estimate was 144 kg too high until it was calibrated. And the estimate is only as good as the refill records. Since then the dashboard asks for confirmation before registering a refill.

## Late November: the router moved the boiler

On 29 November the whole house was restarted. The router gave the controller a new IP address, and the integration kept knocking on the old one. The boiler itself was running fine.

The fix was two parts. The router got a fixed reservation for the controller. And 0.0.16 searches for the controller by serial number with a broadcast when it stops answering, at most every ten minutes, and stores the new address. There is also a Reconfigure step for the address, so you never have to remove the integration and lose the silo history.

## December: from estimate to warning

On 2 December the silo ran dry again, with no warning. `Refill soon` had been on, but nobody looks at a dashboard every day, and the boiler stood still for about 14 hours. That alarm gave a new factor sample, 1.30.

So the last piece was notifications, built as plain Home Assistant automations on top of the entities:

- the `Days left` tile turns red at two days or less
- a normal push when `Days left` drops below one
- a critical push when the boiler stops, held back until morning if it happens at night

The stop push started out as "no fuel only". On 4 December the boiler stopped for eight hours in operating state 11 with plenty of pellets in the silo, and the raw alarm flag read 2. No push went out, and the boiler water fell from 71 to 24 °C before someone restarted it. The automation now fires on any operating state outside the normal ones (0, 2, 5, 7, 9) for five minutes, and puts the code in the message.

Then the first full cycle with warnings:

| When | What happened |
|---|---|
| 8 Dec, evening | `Refill soon` on, about 36 kg left |
| 9 Dec, late evening | push: less than one day left, about 16 kg |
| 10 Dec, afternoon | 150 kg refilled and registered, about 5 kg left by the estimate |

No dry run, no cold house. Consumption over that week was about 17 kg a day.

## What it is like to live with

Before, the silo was checked by looking into it, and the boiler ran dry roughly every ten days in cold weather. Now the phone says when to buy pellets and when to fill. How close the estimate is to the real level will only show at the next empty silo, because the last refill came before it ran dry. The estimate needs one habit: press `Register refill` after every refill. If it drifts, `Calibrate silo level` sets it straight.

The surprises were all about the edges, not the protocol: a counter that is not quite kilograms, a router that reshuffles addresses, a button pressed twice, and a stop code nobody had seen before.

## Example automations

Replace `notify.mobile_app_your_phone` with your own phone's notify service.

```yaml
- alias: Pellets - less than one day left
  triggers:
    - trigger: numeric_state
      entity_id: sensor.nbe_days_left
      below: 1
  actions:
    - action: notify.mobile_app_your_phone
      data:
        title: Refill pellets soon
        message: >-
          About {{ states('sensor.nbe_pellets_left') | float(0) | round(0) | int }} kg left.
  mode: single

- alias: Boiler - critical push when it stops
  triggers:
    - trigger: template
      value_template: >-
        {% set s = states('sensor.nbe_operating_state') %}
        {{ is_number(s) and (s | float) not in [0, 2, 5, 7, 9] }}
      for: "00:05:00"
  actions:
    - action: notify.mobile_app_your_phone
      data:
        title: >-
          {{ 'Out of pellets' if states('sensor.nbe_operating_state') | float(0) == 20 else 'Boiler stopped' }}
        message: "Operating state {{ states('sensor.nbe_operating_state') | float(0) | int }}."
        data:
          ttl: 0
          priority: high
          channel: Boiler critical
  mode: single
```

On Android, the critical push only breaks through Do Not Disturb if you allow that for its notification channel in the phone's settings.

## Still open

- Operating state 11 and raw alarm value 2 are not decoded. The alarm entity shows unknown for them.
- The counter factor still rests on few samples. Each no-fuel alarm adds one, and refilling before empty adds none.
- Calibrating the auger on the controller would let the factor be set to 1.0.
