# README notes (to include later)

## Limitations
- Price history is simulated; predictions only show that the pipeline works.
- The model is a simple linear regression.
- The scheduler needs a machine that is always on (a server for real use).

## Security
- Only load `model.pkl` files you created yourself: loading a pickle file can execute arbitrary code.

## Responsible scraping
- Check robots.txt and terms, use delays and a clear User-Agent.