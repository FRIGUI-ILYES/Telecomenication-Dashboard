"""
Theme configuration for the Tunisie Telecom Dashboard
This file centralizes all color definitions and styling constants
"""

# Color Palette
COLORS = {
    'primary': '#2563eb',        # Indigo 600
    'secondary': '#0d9488',      # Teal 600
    'accent': '#6366f1',         # Indigo 500
    'light_accent': '#e0e7ff',   # Light indigo
    'accent_hover': '#4338ca',   # Indigo 700
    'success': '#10b981',        # Emerald 500
    'warning': '#f59e42',        # Amber 500
    'danger': '#ef4444',         # Red 500
    'info': '#38bdf8',           # Sky 400
    'background': '#f9fafb',     # Lightest gray
    'card_background': '#ffffff',# White
    'text': '#1e293b',           # Slate 800
    'text_secondary': '#475569', # Blue Gray 600
    'text_muted': '#94a3b8',     # Muted blue gray
    'border': '#e5e7eb',         # Light gray border
}

# Typography
TYPOGRAPHY = {
    'font_family': "'Poppins', 'Inter', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
    'heading_weight': 600,
    'body_weight': 400,
}

# Spacing and Sizing
SIZING = {
    'border_radius': '12px',
    'card_shadow': '0 8px 30px rgba(0, 0, 0, 0.3)',
    'sidebar_width': '250px',
    'sidebar_collapsed_width': '70px',
    'header_height': '60px',
    'transition_speed': '0.3s',
}

# Plotly Chart Theme Configuration
PLOTLY_THEME = {
    'layout': {
        'font': {
            'family': TYPOGRAPHY['font_family'],
            'color': COLORS['text'],
            'size': 12
        },
        'title': {
            'font': {
                'color': COLORS['text'],
                'size': 16,
                'weight': TYPOGRAPHY['heading_weight']
            },
            'x': 0.5,
            'xanchor': 'center'
        },
        'legend': {
            'font': {
                'color': COLORS['text'],
                'size': 12
            },
            'bgcolor': 'rgba(0,0,0,0)',
            'bordercolor': COLORS['border'],
            'borderwidth': 1
        },
        'colorway': [
            COLORS['primary'],
            COLORS['secondary'],
            COLORS['accent'],
            '#0288D1',
            '#388E3C',
            '#F57C00',
            '#D32F2F',
            '#7B1FA2',
            '#C2185B',
            '#455A64'
        ],
        'plot_bgcolor': COLORS['background'],
        'paper_bgcolor': COLORS['background'],
        'xaxis': {
            'gridcolor': COLORS['border'],
            'zerolinecolor': COLORS['border'],
            'tickfont': {'color': COLORS['text_secondary']},
            'title': {'font': {'color': COLORS['text']}}
        },
        'yaxis': {
            'gridcolor': COLORS['border'],
            'zerolinecolor': COLORS['border'],
            'tickfont': {'color': COLORS['text_secondary']},
            'title': {'font': {'color': COLORS['text']}}
        },
        'margin': {'t': 40, 'b': 40, 'l': 40, 'r': 40},
        'hovermode': 'closest',
        'hoverlabel': {
            'bgcolor': COLORS['card_background'],
            'font': {'color': COLORS['text']}
        },
        'annotations': [
            {'font': {'color': COLORS['text']}}
        ]
    },
    'config': {
        'displayModeBar': False,
        'responsive': True
    },
    'bar': {
        'textfont': {'color': COLORS['text']},
        'marker': {'line': {'width': 0}}
    },
    'pie': {
        'textfont': {'color': COLORS['text']},
        'outsidetextfont': {'color': COLORS['text']},
        'insidetextfont': {'color': COLORS['text']},
        'textinfo': 'percent+label',
        'textposition': 'auto',
        'hoverinfo': 'label+percent+value',
        'marker': {'line': {'width': 1, 'color': COLORS['border']}}
    }
}

# Component Styles
COMPONENT_STYLES = {
    # Card styles
    'card': {
        'border_radius': SIZING['border_radius'],
        'box_shadow': SIZING['card_shadow'],
        'background': COLORS['card_background'],
        'padding': '20px',
        'margin_bottom': '25px',
    },
    
    # Button styles
    'button_primary': {
        'background': COLORS['secondary'],
        'color': COLORS['text'],
        'border': f'1px solid {COLORS["secondary"]}',
        'hover_background': COLORS['accent_hover'],
        'hover_border': COLORS['accent_hover'],
    },
    
    'button_secondary': {
        'background': 'transparent',
        'color': COLORS['secondary'],
        'border': f'1px solid {COLORS["secondary"]}',
        'hover_background': COLORS['light_accent'],
        'hover_color': COLORS['secondary'],
    },
    
    # Input styles
    'input': {
        'border': f'1px solid {COLORS["border"]}',
        'border_radius': SIZING['border_radius'],
        'background': COLORS['card_background'],
        'color': COLORS['text'],
        'focus_border': COLORS['secondary'],
        'focus_shadow': f'0 0 0 1px {COLORS["secondary"]}',
        'placeholder_color': COLORS['text_muted'],
    },
    
    # KPI card styles
    'kpi_card': {
        'background': COLORS['card_background'],
        'border_radius': SIZING['border_radius'],
        'box_shadow': SIZING['card_shadow'],
        'title_color': COLORS['text'],
        'value_color': COLORS['secondary'],
        'icon_background': COLORS['light_accent'],
        'icon_color': COLORS['secondary'],
    },
    
    # Table styles
    'table': {
        'header_background': COLORS['primary'],
        'header_text': COLORS['text'],
        'cell_background': COLORS['card_background'],
        'cell_text': COLORS['text_secondary'],
        'border': COLORS['border'],
    },
    
    # Chart container styles
    'chart': {
        'background': COLORS['card_background'],
        'border_radius': SIZING['border_radius'],
        'box_shadow': SIZING['card_shadow'],
        'accent_line': COLORS['secondary'],
    },
}

# Helper function to get style dictionaries for components
def get_style(component_type):
    """Returns style dictionary for the specified component type"""
    return COMPONENT_STYLES.get(component_type, {})

# Helper function to apply Plotly theme to a figure
def apply_theme_to_figure(fig):
    """Applies the theme styling to a Plotly figure"""
    # Apply layout settings
    fig.update_layout(
        font=PLOTLY_THEME['layout']['font'],
        paper_bgcolor=PLOTLY_THEME['layout']['paper_bgcolor'],
        plot_bgcolor=PLOTLY_THEME['layout']['plot_bgcolor'],
        margin=PLOTLY_THEME['layout']['margin'],
        legend=PLOTLY_THEME['layout']['legend'],
        xaxis=PLOTLY_THEME['layout']['xaxis'],
        yaxis=PLOTLY_THEME['layout']['yaxis'],
        hoverlabel=PLOTLY_THEME['layout']['hoverlabel']
    )
    
    # Apply specific styling based on chart type
    if fig.data:
        for trace in fig.data:
            if trace.type == 'bar':
                if not trace.textfont or not trace.textfont.color:
                    trace.update(textfont=dict(color=COLORS['text']))
            elif trace.type == 'pie':
                trace.update(
                    textfont=dict(color=COLORS['text']),
                    insidetextfont=dict(color=COLORS['text']),
                    outsidetextfont=dict(color=COLORS['text'])
                )
    
    return fig 