# Tirumala crowd forecast

[![Daily update](https://github.com/sigevamsikrishna123/tirumala-crowd/actions/workflows/daily.yml/badge.svg)](https://github.com/sigevamsikrishna123/tirumala-crowd/actions/workflows/daily.yml)

A website that forecasts how many pilgrims will have darshan at the Tirumala temple each day, and how long the free darshan queue will be. It collects new data and retrains itself every day, at no cost.

**[Open the website](https://sigevamsikrishna123.github.io/tirumala-crowd/)**

> Testing stage. Forecasts may be wrong. This is not an official TTD website.

![Home screen showing the day's forecast, waiting time and weather](docs/home.png)

## Why

Tirumala receives about 63,000 to 90,000 pilgrims on most days, and the free queue can take anywhere from a few hours to more than a day. Pilgrims plan their trips without knowing which days will be quieter. This project uses public data to help them choose.

## What it does

- Forecasts the pilgrim count for any date up to 31 December 2036
- Forecasts the waiting time for free darshan
- Explains each forecast, showing what raises or lowers it
- Shows a calendar with tithi, nakshatra, festivals and holidays
- Shows its own accuracy, comparing past forecasts with real counts

## Results

Tested on 176 days between 29 March and 31 December 2026. Each day was forecast using only the days before it.

| Method | Average miss per day |
|---|---|
| Learned forecast | 4,026 pilgrims (about 5%) |
| Points forecast | 5,075 pilgrims |
| Guessing the average so far | 7,145 pilgrims |

The factors were chosen after studying the 2026 data, so results on new days may be a little worse. The website's Learning tab shows the latest figures.

## How it works

```
TTD bulletins + weather  ->  update.py  ->  data.json  ->  index.html
                          (GitHub Actions)               (trains in the browser)
```

1. **Collect.** `update.py` runs three times a day on GitHub Actions. It reads the pilgrim count and waiting time from TTD's public bulletins, and the weather from Open-Meteo.
2. **Learn.** The page trains a ridge regression model on every day collected so far. It uses weekdays, public and school holidays, festivals, tithi, temperature and rain, then corrects for how recent days turned out.
3. **Compare.** A simpler points forecast runs beside it. The learned forecast is used only while it is more accurate.
4. **Test new ideas safely.** New rules run in a "Being tested" section first, without changing the forecast.

### What the data showed

- Saturdays and Sundays bring about 6,500 to 7,000 more pilgrims than a Tuesday or Wednesday. Thursdays bring about 8,600 fewer.
- Vaikunta Dwara Darshan adds about 10,000 pilgrims a day.
- Some festival days are quieter than normal, not busier. Dhwajarohanam and Uttana Ekadashi were low in 2024, 2025 and 2026.
- Festivals follow the lunar calendar, so their dates are worked out from the tithi and nakshatra, not from last year's date.

## Built with

- **Website:** HTML, CSS and JavaScript, with no frameworks
- **Data collection:** Python, standard library only
- **Automation and hosting:** GitHub Actions and GitHub Pages
- **Calendar:** tithi and nakshatra calculated with Swiss Ephemeris

## Limits

- TTD does not publish hourly counts, so the busy-hours chart is based on muhurtam timings and is untested.
- The count is the number of people who completed darshan. Ticket and token limits affect it, and the model does not see them.
- It cannot read news, such as a VIP visit or a sudden rule change.
- Most festivals appear only once in the training data.

## Run it yourself

```
git clone https://github.com/sigevamsikrishna123/tirumala-crowd
cd tirumala-crowd
python3 update.py              # collect the latest data
python3 -m http.server 8000    # then open http://localhost:8000
```

To host your own copy, fork the repository, set **Settings > Pages > Source** to **GitHub Actions**, and run **Daily update** from the **Actions** tab.

| File | Purpose |
|---|---|
| `index.html` | The website and the forecasting model |
| `update.py` | Collects counts, waiting times and weather |
| `data.json` | The collected data |
| `tools/calendar_rules.py` | Works out tithi, star and festival dates for a year |
| `manual.csv` | Corrections and special days added by hand |
| `.github/workflows/daily.yml` | Runs the update and puts the website online |

## Looking after it

**Add or correct a day.** Edit `manual.csv`. Its rows replace the collected figures.

```
date,count,wait,note,exclude
2027-02-10,41000,,Temple closed for some hours,yes
```

- `wait` is that morning's free darshan wait, in hours.
- `exclude` set to `yes` keeps an unusual day out of the training.

**If the daily update fails.** Open the failed run under **Actions** to see why. If no count has arrived for more than 4 days, TTD may have changed its page. Add the days to `manual.csv` until `update.py` is fixed. If the schedule has stopped, open **Daily update** and choose **Enable workflow** or **Run workflow**.

**Dates.** The calendar runs to 31 December 2036. Tithi, nakshatra and sunrise are calculated. From 2028, Brahmotsavam, Vaikunta Dwara Darshan, school breaks and public holidays are expected dates, so check them against TTD and state announcements each year. Forecasts more than a year ahead are rough and assume today's crowd size.

**Eclipses and closures.** When the temple closes for some hours, add that day to `manual.csv` with `exclude` set to `yes`.

## Credits

Idea, temple knowledge and testing by [sigevamsikrishna123](https://github.com/sigevamsikrishna123). Code written with the help of Claude, an AI assistant.

Data: [TTD News](https://news.tirumala.org/category/darshan/) and [Open-Meteo](https://open-meteo.com/).
