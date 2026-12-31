# Tirumala crowd forecast

A website that forecasts the crowd at Tirumala. It runs on GitHub's free plan and does not need Claude. This is not an official TTD website.

## Set it up

1. Create a free account at github.com.
2. Tap **+**, then **New repository**. Name it `tirumala-crowd`, choose **Public**, turn on **Add README**, and create it.
3. Open **Settings > Pages**. Under **Source**, choose **GitHub Actions**.
4. Open **Settings > Actions > General**. Under **Workflow permissions**, choose **Read and write permissions**, and save.
5. Go back to **Code**. Tap **Add file > Upload files**, choose `index.html`, `data.json`, `update.py` and `manual.csv`, and commit.
6. Tap **Add file > Create new file**. Type the name `.github/workflows/daily.yml` exactly, paste in the text of `daily.yml`, and commit.
7. Open **Actions**. A green tick on **Daily update** means it works. Your website is at `https://sigevamsikrishna123.github.io/tirumala-crowd/`.

## What happens each day

At about 10:47 am, 2:17 pm and 7:47 pm India time, GitHub runs `update.py`. It reads TTD's newest bulletins and the Open-Meteo weather, saves them in `data.json`, and updates the website. GitHub sometimes starts late. The page retrains its forecast from the new counts each time someone opens it.

## Add or correct a day yourself

Edit `manual.csv` on GitHub. Your rows replace the collected figures.

    date,count,wait,note,exclude
    2027-01-01,78000,12,,
    2027-02-10,41000,,Temple closed for some hours,yes

- `wait` is that morning's free darshan wait, in hours.
- `exclude` = yes keeps an unusual day out of the training.

## If something goes wrong

- **A red cross in Actions:** open it to read the reason. If no new count has come for more than 4 days, TTD may have changed its page. Add the days to `manual.csv` until `update.py` is fixed.
- **The daily update has stopped:** open **Actions > Daily update** and tap **Enable workflow** or **Run workflow**.
- **Dates:** the calendar and festival dates end on 31 January 2028 and need extending before then.
