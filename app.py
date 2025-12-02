import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import json
import textwrap
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Russo-Ukrainian War Dashboard",
    page_icon="🇺🇦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for dark theme and styling
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        padding: 2rem 0 1rem 0;
        background-color: #1e1e1e;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .section-header {
        padding: 1rem;
        background-color: #2e2e2e;
        border-radius: 5px;
        margin: 2rem 0 1rem 0;
    }
    .info-box {
        background-color: #2e2e2e;
        padding: 1.5rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)

# Load Mapbox token from secrets
try:
    mapbox_access_token = st.secrets["mapbox_token"]
except:
    st.error("⚠️ Mapbox token not found! Please add it to .streamlit/secrets.toml")
    st.stop()

# Cache data loading
@st.cache_data
def load_death_data():
    df = pd.read_pickle("ukr_death.pkl")
    df['TIMESTAMP'] = df['EVENT_DATE'].apply(lambda x: x.timestamp())
    return df

@st.cache_data
def load_background_data():
    return pd.read_pickle('ukr_background.pkl')

@st.cache_data
def load_foreign_aid_dropdowns():
    return pd.read_csv("Foreign Aid/first_row_filtered.csv", index_col=0)

@st.cache_data
def load_foreign_aid_dataset():
    df = pd.read_csv("Foreign Aid/Foreign_aid.csv")
    country_coor_df = pd.read_csv("Foreign Aid/country_coord.csv").iloc[:, :-4]
    merged_df = pd.merge(df, country_coor_df, left_on="Country", right_on="country", how="inner")

    for c in df.columns[1:]:
        merged_df[c] = merged_df[c].astype(float)
    return merged_df

@st.cache_data
def load_geojson_ukr():
    with open("ukr.geojson", 'r') as file:
        return json.load(file)

@st.cache_data
def load_geojson_world():
    with open("./Foreign Aid/world-countries.geojson", "r") as f:
        return json.load(f)

# Load all data
df = load_death_data()
bgd_df = load_background_data()
foreign_aid_dropdowns = load_foreign_aid_dropdowns()
foreign_aid_dropdowns_choices = foreign_aid_dropdowns['display_name'].to_list()
foreign_aid_df = load_foreign_aid_dataset()
geojson_data = load_geojson_ukr()
geojson_world = load_geojson_world()

# Background information texts
bkg_paras = {
    'relig': "Ukraine has a strong Orthodox Christian tradition. There are two main Orthodox churches: the independent Ukrainian Orthodox Church and the Ukrainian Orthodox Church - Moscow Patriarchate, which is linked to the Russian Orthodox Church. The relationship between these churches reflects broader tensions between Ukraine and Russia. The Moscow-linked church is seen by many as a symbol of Russian influence in Ukraine. This divide is part of the complex cultural and political issues fueling the Russo-Ukraine crisis, as many Ukrainians view Russian involvement as a threat to their sovereignty.",
    'lang': "In Ukraine, people speak two main languages: Ukrainian and Russian. Ukrainian is the official language, and most people speak it in the western and central parts of the country. Russian is spoken more in the eastern and southern parts, where many people feel closer to Russia. This language divide is connected to the broader tensions between Ukraine and Russia. Some Russian speakers in Ukraine have felt sympathy for Russia, while many Ukrainian speakers see Russian influence as a threat to their country's independence. This linguistic divide is part of the complex factors fueling the Russo-Ukraine crisis.",
    'Income': "Socio-economic conditions vary depending on where you are in the country. In western Ukraine, the economy tends to be more focused on agriculture and small businesses. The region is known for its scenic landscapes and traditional culture. In central Ukraine, where the capital Kyiv is located, there is a mix of industry, finance, and services. This area is more urban and has a higher standard of living. In eastern and southern Ukraine, the economy is based more on heavy industry, such as steel and coal. These regions have been affected by the ongoing conflict with Russia, which has impacted jobs and development."
}

# Visualization functions
def update_bg_graph(value):
    if value == 'relig':
        color_mapping = {
            'Ukrainian Orthodox': 'blue',
            'Atheist': 'yellow',
            'Other': 'green',
            'Russian Orthodox': 'red'
        }
        area = 'Denomination'
        hover_info = {'Denom. Percentage': ':.0%', 'geo_loc': False}
    elif value == 'lang':
        color_mapping = {
            'Ukrainian': 'blue',
            'Russian': 'red',
            'Other': 'green'
        }
        area = 'Language'
        hover_info = {'Lang. Percentage': ':.0%', 'geo_loc': False}
    else:  # Income
        fig = px.choropleth_mapbox(
            data_frame=bgd_df,
            geojson=geojson_data,
            locations='geo_loc',
            color='Income',
            color_continuous_scale=px.colors.sequential.Teal,
            featureidkey='properties.shapeISO',
            mapbox_style='carto-darkmatter',
            center={"lat": 48.8, "lon": 31.8},
            height=400,
            zoom=4.5,
            hover_name='shapeName',
            hover_data={'geo_loc':False}
        ).update_traces(
            marker_line_color='black'
        ).update_layout(
            margin=dict(l=0, r=0, b=0, t=0),
            coloraxis_colorbar=dict(
                x=0.99,
                y=0.5,
                yanchor="middle",
                xanchor="right",
                bgcolor="rgba(255, 255, 255, 0.5)"
            ),
        )
        return fig

    fig = px.choropleth_mapbox(
        data_frame=bgd_df,
        geojson=geojson_data,
        locations='geo_loc',
        color=area,
        color_discrete_map=color_mapping,
        featureidkey='properties.shapeISO',
        mapbox_style='carto-darkmatter',
        center={"lat": 48.8, "lon": 31.8},
        height=400,
        zoom=4.5,
        hover_name='shapeName',
        hover_data=hover_info
    ).update_traces(
        marker_line_color='black'
    ).update_layout(
        margin=dict(l=0, r=0, b=0, t=0),
        legend=dict(
            yanchor="top",
            y=0.5,
            xanchor="left",
            x=0.01,
            bgcolor='rgba(255, 255, 255, 0.7)'
        )
    )
    return fig

def update_graph(dates):
    temp_df = df[(df.TIMESTAMP >= dates[0]) & (df.TIMESTAMP <= dates[1])]
    events = temp_df["SUB_EVENT_TYPE"].unique()

    traces = []
    for event in events:
        trace = go.Scattermapbox(
            lat=temp_df.loc[temp_df["SUB_EVENT_TYPE"] == event, "LATITUDE"],
            lon=temp_df.loc[temp_df["SUB_EVENT_TYPE"] == event, "LONGITUDE"],
            mode='markers',
            marker=go.scattermapbox.Marker(
                size=25 * np.log10(temp_df.loc[temp_df["SUB_EVENT_TYPE"] == event, "FATALITIES"] + 1),
                color=temp_df.loc[temp_df["SUB_EVENT_TYPE"] == event, "COLOR"],
                opacity=0.7
            ),
            hovertemplate=temp_df.loc[temp_df["SUB_EVENT_TYPE"] == event, "NOTES"].apply(
                lambda txt: '<br>'.join(textwrap.wrap(txt, width=50))
            ),
            hoverlabel=dict(
                namelength=0,
                bgcolor='white',
                bordercolor='black',
                font=dict(color='black'),
            ),
            name=event
        )
        traces.append(trace)

    figure = go.Figure(data=traces).update_layout(
        autosize=True,
        margin=go.layout.Margin(l=0, r=0, b=0, t=0),
        hovermode='closest',
        height=800,
        showlegend=True,
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01,
            bgcolor='rgba(255, 255, 255, 0.7)'
        ),
        mapbox=dict(
            accesstoken=mapbox_access_token,
            center=dict(lat=47, lon=29),
            zoom=5,
            style='dark'
        ),
    )
    return figure

def get_col_and_df(aid_type):
    col = foreign_aid_dropdowns[foreign_aid_dropdowns['display_name'] == aid_type].index[0]
    foreign_aid_df_ = foreign_aid_df[foreign_aid_df[col] > 0]
    return col, foreign_aid_df_

def update_foreign_aid(aid_type):
    col, foreign_aid_df_ = get_col_and_df(aid_type)

    fig = px.choropleth_mapbox(
        foreign_aid_df_,
        geojson=geojson_world,
        locations='country',
        color=col,
        color_continuous_scale='Oryel_r',
        featureidkey='properties.name',
        hover_name='country',
        hover_data={col: ':.2f', 'country': False},
        mapbox_style='carto-darkmatter',
        center={"lat": 50, "lon": 10},
        height=500,
        zoom=2.5,
    ).update_layout(
        margin=dict(l=0, r=0, b=0, t=0),
    )
    return fig

def update_foreign_aid_bar(aid_type, log_scale_list):
    col, foreign_aid_df_ = get_col_and_df(aid_type)
    foreign_aid_df_ = foreign_aid_df_.sort_values(by=col, ascending=False)

    fig = px.bar(
        foreign_aid_df_,
        x='country',
        y=col,
        color=col,
        color_continuous_scale='Oryel_r',
        height=500,
        log_y=bool(log_scale_list)
    ).update_layout(
        xaxis_title='Country',
        yaxis_title=aid_type,
        xaxis={'tickangle': 45},
        margin=dict(l=0, r=0, b=100, t=0),
        showlegend=False
    )
    return fig

# ============================================================
# STREAMLIT APP LAYOUT
# ============================================================

# Header
st.markdown("""
    <div class="main-header">
        <h1>At a Glance: The Russo-Ukrainian War</h1>
        <p><i>Jonathan Day & Settasit Chitphentom - April 2024</i></p>
    </div>
    """, unsafe_allow_html=True)

# Background Section
st.markdown('<div class="section-header"><h3>Background</h3></div>', unsafe_allow_html=True)

st.markdown("""
<div class="info-box">
Origins of the ongoing conflict between Russia and Ukraine stem from the 2013-2014 Revolution of Dignity protests and subsequent annexation of Crimea.
The revolution started with protests in late 2013 when Ukrainians demanded closer ties with the European Union instead of Russia.
These protests led to the removal of President Viktor Yanukovych in early 2014. Soon after, Russia annexed Crimea, a southern peninsular region of Ukraine, in a move
that incited international condemnation.

Following the annexation, pro-Russian separatists in eastern Ukraine, particularly in the Donetsk and Luhansk regions, started fighting against the Ukrainian government.
Russia has been accused of supporting these separatists with weapons and soldiers, which it denies. The conflict has caused significant destruction and loss of life, and it has displaced many people from their homes.
Efforts to establish peace have been challenging, with ongoing fighting and political tensions between Russia and Ukraine.
</div>
""", unsafe_allow_html=True)

# Background Information on Ukraine
st.markdown('<div class="section-header"><h4>Background Information on Ukraine</h4></div>', unsafe_allow_html=True)

col1, col2 = st.columns([1, 3])

with col1:
    bkg_selection = st.selectbox(
        'Select Background Info:',
        options=['relig', 'lang', 'Income'],
        format_func=lambda x: {'relig': 'Religion', 'lang': 'Language', 'Income': 'Income'}[x],
        key='background_selector'
    )
    st.markdown(f"<div class='info-box' style='font-size: 0.9em;'>{bkg_paras[bkg_selection]}</div>", unsafe_allow_html=True)
    st.caption("Information sourced from the World Values Survey - Wave 7 Documentation.")

with col2:
    fig_bg = update_bg_graph(bkg_selection)
    st.plotly_chart(fig_bg, use_container_width=True)

# Conflict Escalation Section
st.markdown('<div class="section-header"><h3>Reaching a Boiling Point, Invasion, and Sustained Conflict</h3></div>', unsafe_allow_html=True)

st.markdown("""
<div class="info-box">
The buildup to the Russian invasion of Ukraine began months before the actual invasion in February 2022. In late 2021, reports surfaced about a large-scale
Russian military buildup near Ukraine's borders. Russia had been amassing troops, tanks, and heavy artillery in areas surrounding Ukraine, including along the
eastern border and in the occupied Crimean Peninsula. Satellite imagery and intelligence reports indicated a significant increase in military activity in these areas.

Russia's military buildup raised concerns internationally, with many fearing that it signaled preparations for a large-scale invasion. Russian officials denied any
intention of invading Ukraine, insisting that their troop movements were routine exercises or defensive measures. However, Ukraine and its Western allies viewed the
buildup as a direct threat.

In addition to the military presence, there were also political and diplomatic tensions. Russia demanded that NATO and Western countries ensure Ukraine would never
join the alliance, a condition that was rejected. Russia also accused Ukraine of mistreating ethnic Russians and Russian speakers in the eastern part of the country,
although these claims were disputed.

Amid the rising tensions, diplomatic efforts were made to de-escalate the situation. Leaders from various countries attempted to mediate and negotiate with Russia,
urging restraint and peaceful resolution. Despite these efforts, the situation remained tense.

As winter 2022 approached, the world watched nervously, anticipating potential conflict. On February 24, 2022, Russia launched a full-scale invasion of Ukraine,
moving troops and heavy weaponry across multiple points of entry. The invasion was widely condemned internationally and has since led to a humanitarian crisis,
significant loss of life, and a protracted conflict between the two countries.

The Russian buildup and subsequent invasion have had profound consequences, both regionally and globally. It has led to economic sanctions against Russia, military
support for Ukraine, and ongoing international efforts to find a peaceful resolution to the conflict.
</div>
""", unsafe_allow_html=True)

# Fatalities Map Section
st.markdown('<div class="section-header"><h4>2018-2024: A Country Invaded</h4></div>', unsafe_allow_html=True)

st.info('The below map displays all fatality-producing events during the leadup to and during the Russo-Ukrainian Conflict. Current as of March 8th, 2024. **The size of the event icons are produced on a log-scale.**')

# Date slider with custom marks
date_min = df.TIMESTAMP.min()
date_max = df.TIMESTAMP.max()

col_slider = st.container()
with col_slider:
    date_range = st.slider(
        'Select Date Range:',
        min_value=float(date_min),
        max_value=float(date_max),
        value=(float(date_min), float(date_max)),
        format="",
        key='date_slider'
    )

    # Display selected dates
    start_date = datetime.fromtimestamp(date_range[0]).strftime('%B %Y')
    end_date = datetime.fromtimestamp(date_range[1]).strftime('%B %Y')
    st.caption(f"Selected range: {start_date} to {end_date}")

fig_fatalities = update_graph(date_range)
st.plotly_chart(fig_fatalities, use_container_width=True)
st.caption("Data sourced from the Armed Conflict Location & Event Data Project (ACLED) - Ukraine Conflict Monitor.")

# International Support Section
st.markdown('<div class="section-header"><h3>International Monetary Support</h3></div>', unsafe_allow_html=True)

st.markdown("""
<div class="info-box">
Ukraine has received significant financial aid from countries around the world to support its economy and military defense. This assistance comes
in various forms and is aimed at helping Ukraine navigate the complex challenges it faces.

One major area of aid is military support, which includes funding for weapons, equipment, and training. The United States and European countries
have been particularly active in providing Ukraine with military assistance. These resources help Ukraine defend itself against Russian aggression
and enhance its defensive capabilities.

In addition to military aid, Ukraine has received humanitarian and financial assistance. This includes support for refugees, displaced persons, and
civilians affected by the conflict. Humanitarian aid helps provide food, medical care, and shelter to those in need.

Financial assistance also comes in the form of loans and grants aimed at stabilizing Ukraine's economy. This helps Ukraine manage its budget, pay
government salaries, and maintain essential services despite the ongoing conflict.
</div>
""", unsafe_allow_html=True)

col_aid1, col_aid2 = st.columns([2, 1])

with col_aid1:
    aid_type_selection = st.selectbox(
        'Select Aid Type:',
        options=foreign_aid_dropdowns_choices,
        key='aid_type_selector'
    )

with col_aid2:
    log_toggle = st.checkbox('Use Log Scale for Bar Chart', value=False, key='log_toggle')

col_map, col_bar = st.columns(2)

with col_map:
    st.markdown("**Global Aid Distribution**")
    fig_aid_map = update_foreign_aid(aid_type_selection)
    st.plotly_chart(fig_aid_map, use_container_width=True)

with col_bar:
    st.markdown("**Top Donor Countries**")
    fig_aid_bar = update_foreign_aid_bar(aid_type_selection, [1] if log_toggle else [])
    st.plotly_chart(fig_aid_bar, use_container_width=True)

st.caption("Data sourced from the Ukraine Support Tracker.")

# Conclusion Section
st.markdown('<div class="section-header"><h3>Conclusion</h3></div>', unsafe_allow_html=True)

st.markdown("""
<div class="info-box">
The Russo-Ukrainian conflict is a complex and multifaceted crisis with deep historical, political, and cultural roots. Understanding the background,
the escalation, and the international response provides crucial context for comprehending the ongoing situation. As the conflict continues, the
international community remains engaged in supporting Ukraine and seeking pathways to peace.
</div>
""", unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; padding: 2rem;'>
        <p style='color: #888;'>Dashboard created with Streamlit | Data sources: ACLED, World Values Survey, Ukraine Support Tracker</p>
    </div>
    """, unsafe_allow_html=True)
