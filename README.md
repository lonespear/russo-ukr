# Russo-Ukrainian War Dashboard

An interactive Streamlit dashboard visualizing the Russo-Ukrainian conflict from 2018-2024, including background demographics, fatality events, and international aid tracking.

## Features

- **Background Demographics**: Interactive maps showing Ukraine's religious, linguistic, and economic distributions
- **Conflict Timeline**: Scattermap visualization of all fatality-producing events (2018-2024)
- **International Aid Tracker**: Global choropleth maps and bar charts showing financial, military, and humanitarian aid

## Data Sources

- **ACLED** (Armed Conflict Location & Event Data Project) - Ukraine Conflict Monitor
- **World Values Survey** - Wave 7 Documentation
- **Ukraine Support Tracker** - Foreign aid data

## Local Development

### Prerequisites

- Python 3.8+
- Mapbox API token (free tier available at https://account.mapbox.com/)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/lonespear/russo-ukr-dashboard.git
cd russo-ukr-dashboard
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.streamlit/secrets.toml` and add your Mapbox token:
```toml
mapbox_token = "your_mapbox_token_here"
```

4. Run the app:
```bash
streamlit run app.py
```

## Deployment on Streamlit Cloud

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click "New app"
4. Select your repository and branch
5. Set main file path: `app.py`
6. Add secrets in the Streamlit Cloud dashboard:
   - Go to App settings → Secrets
   - Add your Mapbox token:
     ```toml
     mapbox_token = "your_mapbox_token_here"
     ```
7. Deploy!

## Tech Stack

- **Streamlit** - Web framework
- **Plotly** - Interactive visualizations
- **Pandas/GeoPandas** - Data processing
- **Mapbox** - Map tiles and styling

## Authors

Jonathan Day & Settasit Chitphentom - April 2024

## License

This project is for educational purposes.
