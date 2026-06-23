import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from matplotlib.patches import FancyBboxPatch
import warnings
warnings.filterwarnings('ignore')

# -- CONFIG --
COLORS = {
    'dark':      '#0f172a',
    'blue':      '#3b82f6',
    'blue_dark': '#1e40af',
    'emerald':   '#10b981',
    'amber':     '#f59e0b',
    'rose':      '#f43f5e',
    'purple':    '#8b5cf6',
    'slate':     '#64748b',
    'sky':       '#0ea5e9',
    'teal':      '#14b8a6',
    'bg':        '#f8fafc',
    'card_bg':   '#ffffff',
    'grid':      '#e2e8f0',
}

CATEGORY_COLORS = {
    'AI/ML Engineering':   '#8b5cf6',
    'Software Engineering':'#3b82f6',
    'Data Engineering':    '#0ea5e9',
    'Traditional Data':    '#10b981',
    'Product & Design':    '#f59e0b',
    'Marketing':           '#f43f5e',
    'Sales':               '#ef4444',
    'Finance & Accounting':'#6366f1',
    'HR & People':         '#ec4899',
    'Other':               '#94a3b8',
}

def setup_style():
    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Segoe UI', 'Arial', 'Helvetica'],
        'font.size': 11,
        'axes.titlesize': 16,
        'axes.titleweight': 'bold',
        'axes.labelsize': 12,
        'figure.facecolor': COLORS['bg'],
        'axes.facecolor': COLORS['card_bg'],
        'axes.edgecolor': COLORS['grid'],
        'axes.grid': True,
        'grid.color': COLORS['grid'],
        'grid.alpha': 0.5,
        'xtick.color': COLORS['slate'],
        'ytick.color': COLORS['slate'],
    })

# -- DATA --
def load_and_clean():
    df = pd.read_csv('jobs_raw.csv')
    df['published_at'] = pd.to_datetime(df['published_at'], utc=True)
    df['salary_start'] = pd.to_numeric(df['salary_start'], errors='coerce')
    df['salary_end'] = pd.to_numeric(df['salary_end'], errors='coerce')
    df['avg_salary'] = (df['salary_start'] + df['salary_end']) / 2
    df['avg_salary_jt'] = df['avg_salary'] / 1_000_000
    df['skills'] = df['skills'].fillna('')
    df['role'] = df['role'].fillna('')
    df['view_count'] = pd.to_numeric(df['view_count'], errors='coerce').fillna(0).astype(int)
    df['applicant_count'] = pd.to_numeric(df['applicant_count'], errors='coerce').fillna(0).astype(int)
    
    def categorize(row):
        role = row['role'].lower()
        if any(k in role for k in ['machine learning', 'artificial intelligence', 'deep learning', 'llm']):
            return 'AI/ML Engineering'
        if any(k in role for k in ['ai developer', 'ai engineer', 'ai specialist', 'ai product', 'ai software', 'ai creative']):
            return 'AI/ML Engineering'
        if 'ai ' in role and not any(k in role for k in ['retail', 'train', 'maintain', 'affair', 'campaign', 'complaint', 'klaim', 'beauty', 'paid', 'concierge', 'intern']):
            return 'AI/ML Engineering'
        if any(k in role for k in ['data engineer', 'analytics engineer', 'etl']):
            return 'Data Engineering'
        if any(k in role for k in ['data analyst', 'business intelligence', 'bi analyst', 'data scientist', 'bi developer']):
            return 'Traditional Data'
        if any(k in role for k in ['software engineer', 'backend', 'frontend', 'fullstack', 'full stack', 'full-stack', 'devops', 'sre', 'mobile engineer', 'ios engineer', 'android engineer', 'qa engineer', 'quality assurance']):
            return 'Software Engineering'
        if 'developer' in role and not any(k in role for k in ['business', 'sales', 'product']):
            return 'Software Engineering'
        if any(k in role for k in ['product manager', 'product owner', 'product analyst', 'designer', 'ui/', 'ux/', 'ui ', 'ux ']):
            return 'Product & Design'
        if any(k in role for k in ['marketing', 'seo', 'content', 'social media', 'brand']):
            return 'Marketing'
        if any(k in role for k in ['sales', 'business development', 'account executive', 'account manager']):
            return 'Sales'
        if any(k in role for k in ['finance', 'accounting', 'accountant', 'audit', 'tax']):
            return 'Finance & Accounting'
        if any(k in role for k in ['hr ', 'human resource', 'talent', 'recruit', 'people']):
            return 'HR & People'
        return 'Other'
    
    df['category'] = df.apply(categorize, axis=1)
    return df

# -- CHART: TIMELINE --
def chart_timeline(df):
    df_recent = df[df['published_at'] >= '2025-01-01'].copy()
    df_recent['month'] = df_recent['published_at'].dt.to_period('M')
    monthly = df_recent.groupby('month').size()
    
    fig, ax = plt.subplots(figsize=(12, 5))
    x = range(len(monthly))
    bars = ax.bar(x, monthly.values, color=COLORS['blue'], alpha=0.7, width=0.7, edgecolor='white', linewidth=0.5)
    ax.plot(x, monthly.values, color=COLORS['blue_dark'], linewidth=2.5, marker='o', markersize=6, zorder=5)
    bars[-1].set_color(COLORS['emerald'])
    bars[-1].set_alpha(1.0)
    ax.set_xticks(x)
    ax.set_xticklabels([str(p) for p in monthly.index], rotation=45, ha='right')
    ax.set_ylabel('New Job Postings')
    ax.set_title('Hiring Momentum Is Accelerating', pad=15)
    ax.annotate(f'{monthly.values[-1]} new postings\nin June 2026 alone',
                xy=(len(x)-1, monthly.values[-1]),
                xytext=(len(x)-4, monthly.values[-1]*0.95),
                fontsize=10, color=COLORS['emerald'], fontweight='bold',
                arrowprops=dict(arrowstyle='->', color=COLORS['emerald'], lw=1.5))
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    fig.savefig('chart_timeline.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_timeline.png")

# -- CHART: CATEGORIES --
def chart_categories(df):
    cat_counts = df['category'].value_counts().drop('Other', errors='ignore').sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = [CATEGORY_COLORS.get(c, COLORS['slate']) for c in cat_counts.index]
    bars = ax.barh(cat_counts.index, cat_counts.values, color=colors, edgecolor='white', linewidth=0.5, height=0.65)
    for bar, val in zip(bars, cat_counts.values):
        ax.text(bar.get_width() + 3, bar.get_y() + bar.get_height()/2,
                f'{val}', va='center', fontsize=11, fontweight='bold', color=COLORS['dark'])
    ax.set_title('Where Are Companies Hiring? (by Role Category)', pad=15)
    ax.set_xlabel('Number of Active Job Postings')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_xlim(0, cat_counts.max() * 1.15)
    plt.tight_layout()
    fig.savefig('chart_categories.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_categories.png")

# -- CHART: SALARY --
def chart_salary(df):
    tech_cats = ['AI/ML Engineering', 'Data Engineering', 'Traditional Data', 'Software Engineering', 'Product & Design']
    tech_df = df[(df['category'].isin(tech_cats)) & (df['avg_salary_jt'].notna()) & (df['avg_salary_jt'] > 0)].copy()
    order = tech_df.groupby('category')['avg_salary_jt'].median().sort_values(ascending=False).index.tolist()
    fig, ax = plt.subplots(figsize=(12, 6))
    for i, cat in enumerate(order):
        subset = tech_df[tech_df['category'] == cat]['avg_salary_jt']
        jitter = np.random.normal(0, 0.08, size=len(subset))
        ax.scatter(subset, [i]*len(subset) + jitter, 
                   color=CATEGORY_COLORS[cat], alpha=0.5, s=40, edgecolors='white', linewidth=0.3, zorder=3)
        median = subset.median()
        ax.plot([median, median], [i-0.3, i+0.3], color=COLORS['dark'], linewidth=2.5, zorder=4)
        ax.text(median + 0.5, i + 0.35, f'Rp {median:.1f} Jt', fontsize=9, fontweight='bold', color=COLORS['dark'])
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.set_xlabel('Average Monthly Salary (Juta IDR)')
    ax.set_title('Salary Landscape: AI/ML Commands the Highest Ceiling', pad=15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    fig.savefig('chart_salary.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_salary.png")

# -- CHART: AI SCARCITY --
def chart_ai_scarcity(df):
    tech_cats = ['AI/ML Engineering', 'Data Engineering', 'Traditional Data', 'Software Engineering']
    tech_df = df[df['category'].isin(tech_cats)].copy()
    metrics = []
    for cat in tech_cats:
        subset = tech_df[tech_df['category'] == cat]
        has_salary = subset[subset['avg_salary_jt'].notna() & (subset['avg_salary_jt'] > 0)]
        metrics.append({
            'category': cat,
            'count': len(subset),
            'median_salary': has_salary['avg_salary_jt'].median() if len(has_salary) > 0 else 0,
            'remote_hybrid_pct': ((subset['workplace_type'] == 'hybrid') | (subset['workplace_type'] == 'remote')).mean() * 100,
        })
    metrics_df = pd.DataFrame(metrics)
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    fig.suptitle('The Data & AI Talent Landscape: A Closer Look', fontsize=16, fontweight='bold', color=COLORS['dark'], y=1.02)
    colors = [CATEGORY_COLORS[c] for c in metrics_df['category']]
    
    ax = axes[0]
    bars = ax.barh(metrics_df['category'], metrics_df['count'], color=colors, edgecolor='white', height=0.6)
    for bar, val in zip(bars, metrics_df['count']):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, str(val), va='center', fontsize=11, fontweight='bold', color=COLORS['dark'])
    ax.set_title('Open Positions', fontsize=13)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    ax = axes[1]
    bars = ax.barh(metrics_df['category'], metrics_df['median_salary'], color=colors, edgecolor='white', height=0.6)
    for bar, val in zip(bars, metrics_df['median_salary']):
        if val > 0:
            ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height()/2, f'Rp {val:.1f} Jt', va='center', fontsize=10, fontweight='bold', color=COLORS['dark'])
    ax.set_title('Median Salary (Juta/mo)', fontsize=13)
    ax.set_yticklabels([])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    ax = axes[2]
    bars = ax.barh(metrics_df['category'], metrics_df['remote_hybrid_pct'], color=colors, edgecolor='white', height=0.6)
    for bar, val in zip(bars, metrics_df['remote_hybrid_pct']):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, f'{val:.0f}%', va='center', fontsize=11, fontweight='bold', color=COLORS['dark'])
    ax.set_title('Remote/Hybrid Friendly', fontsize=13)
    ax.set_yticklabels([])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    fig.savefig('chart_ai_scarcity.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_ai_scarcity.png")

# -- CHART: SKILLS --
def chart_skills(df):
    all_skills = []
    for s in df['skills'].dropna():
        parts = [p.strip() for p in s.split(',') if p.strip()]
        all_skills.extend(parts)
    skill_counts = pd.Series(all_skills).value_counts().head(20).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(12, 7))
    ai_keywords = ['python', 'sql', 'tensorflow', 'pytorch', 'machine learning', 'deep learning', 'data', 'ai', 'llm', 'analytics', 'tableau', 'power bi']
    bar_colors = [COLORS['purple'] if any(kw in s.lower() for kw in ai_keywords) else COLORS['blue'] for s in skill_counts.index]
    bars = ax.barh(skill_counts.index, skill_counts.values, color=bar_colors, edgecolor='white', height=0.65)
    for bar, val in zip(bars, skill_counts.values):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, str(val), va='center', fontsize=10, fontweight='bold', color=COLORS['dark'])
    ax.set_title('Top 20 Most In-Demand Skills Across All Postings', pad=15)
    ax.set_xlabel('Number of Job Postings Mentioning This Skill')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor=COLORS['purple'], label='Data / AI Related'), Patch(facecolor=COLORS['blue'], label='General / Business')]
    ax.legend(handles=legend_elements, loc='lower right', framealpha=0.9)
    plt.tight_layout()
    fig.savefig('chart_skills.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_skills.png")

# -- CHART: SECTORS --
def chart_sectors(df):
    sector_counts = df['sector'].value_counts().head(12).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(12, 6))
    gradient_colors = plt.cm.Blues(np.linspace(0.3, 0.9, len(sector_counts)))
    bars = ax.barh(sector_counts.index, sector_counts.values, color=gradient_colors, edgecolor='white', height=0.65)
    for bar, val in zip(bars, sector_counts.values):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, str(val), va='center', fontsize=10, fontweight='bold', color=COLORS['dark'])
    ax.set_title('Which Industries Are Hiring the Most?', pad=15)
    ax.set_xlabel('Number of Active Postings')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    fig.savefig('chart_sectors.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_sectors.png")

# -- CHART: WORK ARRANGEMENT --
def chart_work_arrangement(df):
    wp_counts = df['workplace_type'].value_counts()
    fig, ax = plt.subplots(figsize=(7, 7))
    wp_colors = [COLORS['blue'], COLORS['emerald'], COLORS['purple']]
    wedges, texts, autotexts = ax.pie(
        wp_counts.values, labels=wp_counts.index.str.title(),
        colors=wp_colors, autopct='%1.1f%%',
        startangle=140, pctdistance=0.8,
        wedgeprops=dict(width=0.45, edgecolor='white', linewidth=2),
        textprops=dict(fontsize=13)
    )
    for autotext in autotexts:
        autotext.set_fontweight('bold')
        autotext.set_fontsize(12)
    ax.set_title('Work Arrangement Distribution', pad=20, fontsize=14, fontweight='bold')
    plt.tight_layout()
    fig.savefig('chart_work_arrangement.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_work_arrangement.png")

# -- CHART: FUNDING --
def chart_funding(df):
    funding_map = {
        'seriesA': 'Series A', 'seriesB': 'Series B', 'seriesC': 'Series C',
        'seed': 'Seed', 'preSeed': 'Pre-Seed', 'bootstrap': 'Bootstrap',
        'revenue': 'Revenue Stage',
    }
    df_funded = df[df['funding_stage'].isin(funding_map.keys())].copy()
    df_funded['funding_clean'] = df_funded['funding_stage'].map(funding_map)
    stage_order = ['Pre-Seed', 'Seed', 'Bootstrap', 'Series A', 'Series B', 'Series C', 'Revenue Stage']
    counts = df_funded['funding_clean'].value_counts().reindex(stage_order).dropna()
    fig, ax = plt.subplots(figsize=(12, 5))
    gradient_colors = plt.cm.Purples(np.linspace(0.3, 0.9, len(counts)))
    bars = ax.bar(counts.index, counts.values, color=gradient_colors, edgecolor='white', width=0.6)
    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, str(int(val)), ha='center', fontsize=11, fontweight='bold', color=COLORS['dark'])
    ax.set_title('Company Funding Stage vs. Hiring Volume', pad=15)
    ax.set_ylabel('Number of Active Postings')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    fig.savefig('chart_funding.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_funding.png")

# ===================================================================
# NEW DEMAND CHARTS
# ===================================================================

# -- CHART: COMPETITION RATIO (Applicants per Job by Category) --
def chart_demand_competition(df):
    cats_order = ['AI/ML Engineering', 'Data Engineering', 'Traditional Data', 
                  'Software Engineering', 'Product & Design', 'Marketing', 'Sales', 
                  'Finance & Accounting', 'HR & People']
    cat_df = df[df['category'].isin(cats_order)].copy()
    
    metrics = []
    for cat in cats_order:
        subset = cat_df[cat_df['category'] == cat]
        if len(subset) == 0:
            continue
        metrics.append({
            'category': cat,
            'median_applicants': subset['applicant_count'].median(),
            'mean_applicants': subset['applicant_count'].mean(),
            'total_applicants': subset['applicant_count'].sum(),
            'total_jobs': len(subset),
        })
    mdf = pd.DataFrame(metrics).sort_values('median_applicants', ascending=True)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = [CATEGORY_COLORS.get(c, COLORS['slate']) for c in mdf['category']]
    bars = ax.barh(mdf['category'], mdf['median_applicants'], color=colors, edgecolor='white', height=0.6)
    for bar, val in zip(bars, mdf['median_applicants']):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                f'{val:.0f}', va='center', fontsize=11, fontweight='bold', color=COLORS['dark'])
    
    ax.set_title('Median Applicants per Job Posting (Competition Level)', pad=15)
    ax.set_xlabel('Median Number of Applicants')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    fig.savefig('chart_demand_competition.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_demand_competition.png")

# -- CHART: DEMAND SCATTER (Views vs Applicants by Category) --
def chart_demand_scatter(df):
    tech_cats = ['AI/ML Engineering', 'Data Engineering', 'Traditional Data', 'Software Engineering', 'Product & Design']
    tech_df = df[df['category'].isin(tech_cats)].copy()
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    for cat in tech_cats:
        subset = tech_df[tech_df['category'] == cat]
        ax.scatter(subset['view_count'], subset['applicant_count'],
                   color=CATEGORY_COLORS[cat], alpha=0.6, s=60, edgecolors='white', linewidth=0.3,
                   label=f'{cat} (n={len(subset)})')
    
    ax.set_xlabel('Views (Employer Interest / Visibility)')
    ax.set_ylabel('Applicants (Candidate Supply)')
    ax.set_title('Job Demand Map: Views vs. Applicants by Tech Category', pad=15)
    ax.legend(loc='upper left', fontsize=9, framealpha=0.9)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Add quadrant labels
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    xmid = (xlim[0] + xlim[1]) / 2
    ymid = (ylim[0] + ylim[1]) / 2
    ax.axvline(x=xmid, color=COLORS['grid'], linestyle='--', alpha=0.5)
    ax.axhline(y=ymid, color=COLORS['grid'], linestyle='--', alpha=0.5)
    
    ax.text(xlim[1]*0.95, ylim[1]*0.95, 'HIGH COMPETITION\n(Many Views, Many Applicants)', 
            ha='right', va='top', fontsize=8, color=COLORS['rose'], fontweight='bold', alpha=0.7)
    ax.text(xlim[0]+5, ylim[1]*0.95, 'HIDDEN GEMS\n(Low Views, High Applicants)', 
            ha='left', va='top', fontsize=8, color=COLORS['emerald'], fontweight='bold', alpha=0.7)
    ax.text(xlim[1]*0.95, ylim[0]+2, 'HARD TO FILL\n(Many Views, Few Applicants)', 
            ha='right', va='bottom', fontsize=8, color=COLORS['amber'], fontweight='bold', alpha=0.7)
    
    plt.tight_layout()
    fig.savefig('chart_demand_scatter.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_demand_scatter.png")

# -- CHART: CONVERSION RATE (Applicants / Views) --
def chart_demand_conversion(df):
    cats_order = ['AI/ML Engineering', 'Data Engineering', 'Traditional Data',
                  'Software Engineering', 'Product & Design', 'Marketing', 'Sales',
                  'Finance & Accounting', 'HR & People']
    cat_df = df[(df['category'].isin(cats_order)) & (df['view_count'] > 0)].copy()
    cat_df['conversion'] = cat_df['applicant_count'] / cat_df['view_count'] * 100
    
    metrics = []
    for cat in cats_order:
        subset = cat_df[cat_df['category'] == cat]
        if len(subset) == 0:
            continue
        metrics.append({
            'category': cat,
            'median_conversion': subset['conversion'].median(),
            'median_views': subset['view_count'].median(),
        })
    mdf = pd.DataFrame(metrics).sort_values('median_conversion', ascending=True)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = [CATEGORY_COLORS.get(c, COLORS['slate']) for c in mdf['category']]
    bars = ax.barh(mdf['category'], mdf['median_conversion'], color=colors, edgecolor='white', height=0.6)
    for bar, val in zip(bars, mdf['median_conversion']):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                f'{val:.1f}%', va='center', fontsize=11, fontweight='bold', color=COLORS['dark'])
    
    ax.set_title('Application Rate: % of Viewers Who Apply (Conversion)', pad=15)
    ax.set_xlabel('Median Conversion Rate (Applicants / Views x 100)')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    fig.savefig('chart_demand_conversion.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  [OK] chart_demand_conversion.png")

# -- RUN ALL --
if __name__ == '__main__':
    setup_style()
    print("Loading and cleaning data...")
    df = load_and_clean()
    print(f"Loaded {len(df)} jobs.\n")
    
    print("Generating charts...")
    chart_timeline(df)
    chart_categories(df)
    chart_salary(df)
    chart_ai_scarcity(df)
    chart_skills(df)
    chart_sectors(df)
    chart_work_arrangement(df)
    chart_funding(df)
    chart_demand_competition(df)
    chart_demand_scatter(df)
    chart_demand_conversion(df)
    
    # Print demand summary
    print("\n--- DEMAND SUMMARY ---")
    cats = ['AI/ML Engineering', 'Data Engineering', 'Traditional Data', 'Software Engineering']
    for cat in cats:
        subset = df[df['category'] == cat]
        print(f"{cat}: {len(subset)} jobs, median views={subset['view_count'].median():.0f}, median applicants={subset['applicant_count'].median():.0f}")
    
    print("\nAll charts generated!")
