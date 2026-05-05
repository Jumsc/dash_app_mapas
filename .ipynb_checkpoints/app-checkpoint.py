import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
import pandas as pd

# ── datos ──────────────────────────────────────────────────────────────────
df = pd.read_csv("https://raw.githubusercontent.com/lihkir/Uninorte/main/AppliedStatisticMS/DataVisualizationRPython/Lectures/Python/PythonDataSets/intro_bees.csv")

df = df.groupby(['State', 'ANSI', 'Affected by', 'Year', 'state_code'])[['Pct of Colonies Impacted']].mean()
df.reset_index(inplace=True)

# ── app ────────────────────────────────────────────────────────────────────
app = dash.Dash(__name__)

# ── colores ────────────────────────────────────────────────────────────────
colors = {
    'background': '#1a1a2e',
    'card':       '#16213e',
    'accent':     '#e94560',
    'text':       '#ffffff',
    'subtext':    '#a0a0b0',
}

# ── layout ─────────────────────────────────────────────────────────────────
app.layout = html.Div(
    style={'backgroundColor': colors['background'], 'minHeight': '100vh', 'padding': '20px', 'fontFamily': 'Arial'},
    children=[

        # ── encabezado ─────────────────────────────────────────────────────
        html.Div(
            style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '30px',
                   'borderBottom': f"2px solid {colors['accent']}", 'paddingBottom': '15px'},
            children=[
                html.H1("🐝 Bee Colonies Dashboard",
                        style={'color': colors['text'], 'margin': '0',
                               'fontSize': '2em', 'fontWeight': 'bold'}),
                html.Span("  |  USA Bee Colony Health Monitor",
                          style={'color': colors['subtext'], 'fontSize': '1em', 'marginLeft': '10px'})
            ]
        ),

        # ── dropdowns ──────────────────────────────────────────────────────
        html.Div(
            style={'display': 'flex', 'gap': '20px', 'marginBottom': '25px', 'flexWrap': 'wrap'},
            children=[
                html.Div([
                    html.Label("📅 Select Year", style={'color': colors['subtext'], 'marginBottom': '5px', 'display': 'block'}),
                    dcc.Dropdown(
                        id='slct_year',
                        options=[{"label": str(y), "value": y} for y in sorted(df['Year'].unique())],
                        value=2015,
                        multi=False,
                        style={'width': '200px', 'backgroundColor': colors['card'], 'color': '#000'}
                    ),
                ]),
                html.Div([
                    html.Label("🦠 Affected by", style={'color': colors['subtext'], 'marginBottom': '5px', 'display': 'block'}),
                    dcc.Dropdown(
                        id='slct_affected',
                        options=[{"label": a, "value": a} for a in sorted(df['Affected by'].unique())],
                        value=df['Affected by'].unique()[0],
                        multi=False,
                        style={'width': '250px', 'backgroundColor': colors['card'], 'color': '#000'}
                    ),
                ]),
            ]
        ),

        # ── texto output ───────────────────────────────────────────────────
        html.Div(id='output_container',
                 style={'color': colors['accent'], 'marginBottom': '15px', 'fontSize': '1em'}),

        # ── mapa ───────────────────────────────────────────────────────────
        html.Div(
            style={'backgroundColor': colors['card'], 'borderRadius': '10px', 'padding': '15px', 'marginBottom': '25px'},
            children=[
                html.H3("🗺️ Colonies Impacted by State", style={'color': colors['text'], 'marginTop': '0'}),
                dcc.Graph(id='my_bee_map')
            ]
        ),

        # ── gráficos descriptivos ──────────────────────────────────────────
        html.Div(
            style={'display': 'flex', 'gap': '20px', 'flexWrap': 'wrap', 'marginBottom': '25px'},
            children=[
                html.Div(
                    style={'backgroundColor': colors['card'], 'borderRadius': '10px',
                           'padding': '15px', 'flex': '1', 'minWidth': '300px'},
                    children=[
                        html.H3("📊 Avg Impact by Affected by", style={'color': colors['text'], 'marginTop': '0'}),
                        dcc.Graph(id='bar_affected')
                    ]
                ),
                html.Div(
                    style={'backgroundColor': colors['card'], 'borderRadius': '10px',
                           'padding': '15px', 'flex': '1', 'minWidth': '300px'},
                    children=[
                        html.H3("📈 Impact Over Years", style={'color': colors['text'], 'marginTop': '0'}),
                        dcc.Graph(id='line_year')
                    ]
                ),
            ]
        ),

        html.Div(
            style={'backgroundColor': colors['card'], 'borderRadius': '10px', 'padding': '15px'},
            children=[
                html.H3("🏆 Top 10 States Most Impacted", style={'color': colors['text'], 'marginTop': '0'}),
                dcc.Graph(id='bar_states')
            ]
        ),
    ]
)

# ── callbacks ──────────────────────────────────────────────────────────────
@app.callback(
    [Output('output_container', 'children'),
     Output('my_bee_map',       'figure'),
     Output('bar_affected',     'figure'),
     Output('line_year',        'figure'),
     Output('bar_states',       'figure')],
    [Input('slct_year',     'value'),
     Input('slct_affected', 'value')]
)
def update_graph(year_selected, affected_selected):

    container = f"📅 Year: {year_selected}  |  🦠 Affected by: {affected_selected}"

    # ── mapa ───────────────────────────────────────────────────────────────
    dff = df[(df['Year'] == year_selected) & (df['Affected by'] == affected_selected)].copy()

    fig_map = px.choropleth(
        dff,
        locationmode='USA-states',
        locations='state_code',
        scope='usa',
        color='Pct of Colonies Impacted',
        hover_data=['State', 'Pct of Colonies Impacted'],
        color_continuous_scale=px.colors.sequential.YlOrRd,
        labels={'Pct of Colonies Impacted': '% Colonies'},
        template='plotly_dark'
    )
    fig_map.update_layout(
        paper_bgcolor=colors['card'],
        plot_bgcolor=colors['card'],
        font_color=colors['text'],
        margin=dict(l=0, r=0, t=0, b=0)
    )

    # ── bar: affected by (año fijo) ────────────────────────────────────────
    dff_affected = df[df['Year'] == year_selected].groupby('Affected by')[['Pct of Colonies Impacted']].mean().reset_index()
    fig_bar_affected = px.bar(
        dff_affected,
        x='Affected by', y='Pct of Colonies Impacted',
        color='Affected by', template='plotly_dark',
        labels={'Pct of Colonies Impacted': '% Colonies'}
    )
    fig_bar_affected.update_layout(
        paper_bgcolor=colors['card'], plot_bgcolor=colors['card'],
        font_color=colors['text'], showlegend=False,
        margin=dict(l=10, r=10, t=10, b=80)
    )

    # ── line: evolución por año ────────────────────────────────────────────
    dff_year = df[df['Affected by'] == affected_selected].groupby('Year')[['Pct of Colonies Impacted']].mean().reset_index()
    fig_line = px.line(
        dff_year,
        x='Year', y='Pct of Colonies Impacted',
        markers=True, template='plotly_dark',
        labels={'Pct of Colonies Impacted': '% Colonies'}
    )
    fig_line.update_traces(line_color=colors['accent'])
    fig_line.update_layout(
        paper_bgcolor=colors['card'], plot_bgcolor=colors['card'],
        font_color=colors['text'],
        margin=dict(l=10, r=10, t=10, b=40)
    )

    # ── bar: top 10 estados ────────────────────────────────────────────────
    dff_states = df[(df['Year'] == year_selected) & (df['Affected by'] == affected_selected)]
    dff_states = dff_states.nlargest(10, 'Pct of Colonies Impacted')
    fig_states = px.bar(
        dff_states,
        x='State', y='Pct of Colonies Impacted',
        color='Pct of Colonies Impacted',
        color_continuous_scale=px.colors.sequential.YlOrRd,
        template='plotly_dark',
        labels={'Pct of Colonies Impacted': '% Colonies'}
    )
    fig_states.update_layout(
        paper_bgcolor=colors['card'], plot_bgcolor=colors['card'],
        font_color=colors['text'],
        margin=dict(l=10, r=10, t=10, b=80)
    )

    return container, fig_map, fig_bar_affected, fig_line, fig_states


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=9000)