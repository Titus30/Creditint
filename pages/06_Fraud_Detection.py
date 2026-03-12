"""
Intelli-Credit Engine - Fraud Detection Module
Graph Visualization for Fraud Pattern Detection using NetworkX
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import networkx as nx
from pathlib import Path
from datetime import datetime

# Import custom modules
from src.analysis.fraud_graph import FraudGraphAnalyzer
from src.utils.indian_formats import format_currency_inr

# Page configuration
st.set_page_config(page_title="Fraud Detection", page_icon="🔍", layout="wide")

def main():
    st.title("🔍 Fraud Detection & Network Analysis")
    st.markdown("**Detect circular trading, revenue inflation, and suspicious transaction patterns**")
    
    # Initialize fraud analyzer
    analyzer = FraudGraphAnalyzer()
    
    # Sidebar - Analysis Settings
    with st.sidebar:
        st.header("Detection Parameters")
        
        analysis_type = st.selectbox(
            "Analysis Type",
            ["Circular Trading", "Related Party Transactions", "Unusual Patterns", "Comprehensive"]
        )
        
        threshold_amount = st.slider(
            "Minimum Transaction Amount (₹ Lakhs)",
            min_value=1,
            max_value=100,
            value=10
        )
        
        cycle_length = st.slider(
            "Maximum Cycle Length",
            min_value=3,
            max_value=10,
            value=5,
            help="Number of entities in a circular path"
        )
        
        time_window = st.selectbox(
            "Time Window",
            ["Last 30 days", "Last 90 days", "Last 6 months", "Last 1 year"]
        )
        
        st.info("""
        **Detection Capabilities:**
        - Circular fund flows
        - Round-trip transactions
        - Related party anomalies
        - Unusual timing patterns
        - Shell company indicators
        """)
    
    # Demo entity and transaction data
    st.subheader("📊 Fraud Detection Dashboard")
    
    # Generate sample network data
    np.random.seed(42)
    n_entities = 30
    
    # Create entities (companies)
    entities = []
    for i in range(n_entities):
        entity_type = np.random.choice(
            ['Operating Company', 'Shell Company', 'Related Party', 'Vendor', 'Customer'],
            p=[0.5, 0.1, 0.15, 0.15, 0.1]
        )
        entities.append({
            'Entity_ID': f'ENT{i+1:03d}',
            'Name': f'Company {chr(65+i)}' if i < 26 else f'Trading Co {i-25}',
            'Type': entity_type,
            'GSTIN': f'27AA{chr(65+i)}CS{i+1:03d}Z5',
            'Risk_Score': np.random.uniform(0, 100) if entity_type in ['Shell Company', 'Related Party'] else np.random.uniform(0, 50)
        })
    
    df_entities = pd.DataFrame(entities)
    
    # Create transactions between entities
    transactions = []
    n_transactions = 150
    
    for _ in range(n_transactions):
        source = np.random.randint(0, n_entities)
        target = np.random.randint(0, n_entities)
        
        if source != target:
            # Higher amounts for suspicious patterns
            if df_entities.iloc[source]['Type'] in ['Shell Company', 'Related Party'] or \
               df_entities.iloc[target]['Type'] in ['Shell Company', 'Related Party']:
                amount = np.random.uniform(50, 500)  # Lakhs
            else:
                amount = np.random.uniform(5, 100)
            
            transactions.append({
                'Source': df_entities.iloc[source]['Entity_ID'],
                'Target': df_entities.iloc[target]['Entity_ID'],
                'Amount_Lakhs': amount,
                'Date': datetime.now() - pd.Timedelta(days=np.random.randint(0, 180)),
                'Transaction_Type': np.random.choice(['NEFT', 'RTGS', 'Cheque', 'UPI']),
                'Purpose': np.random.choice(['Payment', 'Receipt', 'Loan', 'Investment', 'Advance'])
            })
    
    df_transactions = pd.DataFrame(transactions)
    
    # Build network graph
    G = nx.DiGraph()
    
    # Add nodes
    for _, row in df_entities.iterrows():
        G.add_node(
            row['Entity_ID'],
            name=row['Name'],
            type=row['Type'],
            risk_score=row['Risk_Score']
        )
    
    # Add edges
    for _, row in df_transactions.iterrows():
        if row['Amount_Lakhs'] >= threshold_amount:
            G.add_edge(
                row['Source'],
                row['Target'],
                amount=row['Amount_Lakhs'],
                date=row['Date'].strftime('%Y-%m-%d'),
                type=row['Transaction_Type']
            )
    
    # Detect cycles (circular trading patterns)
    cycles = list(nx.simple_cycles(G, length_bound=cycle_length))
    suspicious_cycles = [cycle for cycle in cycles if len(cycle) >= 3]
    
    # Tabs for different analyses
    tab1, tab2, tab3, tab4 = st.tabs([
        "🕸️ Network Visualization", "🔄 Circular Patterns", "⚠️ Risk Entities", "📋 Detailed Analysis"
    ])
    
    with tab1:
        st.subheader("Transaction Network Graph")
        
        # Calculate node positions using spring layout
        pos = nx.spring_layout(G, k=2, iterations=50)
        
        # Prepare node trace
        node_x = [pos[node][0] for node in G.nodes()]
        node_y = [pos[node][1] for node in G.nodes()]
        
        node_colors = []
        node_sizes = []
        node_labels = []
        
        for node in G.nodes():
            node_data = G.nodes[node]
            risk = node_data.get('risk_score', 50)
            
            # Color based on risk score
            if risk > 70:
                node_colors.append('rgba(231, 76, 60, 0.8)')  # Red - High risk
                node_sizes.append(40)
            elif risk > 50:
                node_colors.append('rgba(243, 156, 18, 0.8)')  # Orange - Medium risk
                node_sizes.append(30)
            else:
                node_colors.append('rgba(52, 152, 219, 0.8)')  # Blue - Low risk
                node_sizes.append(20)
            
            node_labels.append(f"{node_data['name']}<br>Risk: {risk:.1f}")
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=node_labels,
            textposition="top center",
            marker=dict(
                showscale=False,
                color=node_colors,
                size=node_sizes,
                line_width=2
            ),
            name='Entities'
        )
        
        # Prepare edge traces
        edge_traces = []
        
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_data = G.edges[edge]
            
            # Color based on amount
            amount = edge_data.get('amount', 0)
            if amount > 200:
                edge_color = 'rgba(231, 76, 60, 0.3)'  # Red - High value
                edge_width = 3
            elif amount > 100:
                edge_color = 'rgba(243, 156, 18, 0.3)'  # Orange - Medium value
                edge_width = 2
            else:
                edge_color = 'rgba(149, 165, 166, 0.3)'  # Gray - Normal
                edge_width = 1
            
            edge_trace = go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode='lines',
                line=dict(width=edge_width, color=edge_color),
                hoverinfo='text',
                text=f"Amount: ₹ {amount:.1f}L<br>{edge_data.get('type', 'N/A')}",
                showlegend=False
            )
            edge_traces.append(edge_trace)
        
        # Create figure
        fig = go.Figure(
            data=edge_traces + [node_trace],
            layout=go.Layout(
                title='Transaction Network - Entity Relationships',
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20, l=5, r=5, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                height=700
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Network statistics
        st.markdown("### Network Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Entities", G.number_of_nodes())
        
        with col2:
            st.metric("Total Transactions", G.number_of_edges())
        
        with col3:
            avg_degree = sum(dict(G.degree()).values()) / G.number_of_nodes()
            st.metric("Avg Connections", f"{avg_degree:.2f}")
        
        with col4:
            density = nx.density(G)
            st.metric("Network Density", f"{density:.3f}")
    
    with tab2:
        st.subheader("🔄 Detected Circular Patterns")
        
        if suspicious_cycles:
            st.success(f"✅ Detected {len(suspicious_cycles)} potential circular trading patterns")
            
            # Display cycles
            for idx, cycle in enumerate(suspicious_cycles[:10]):  # Show top 10
                with st.expander(f"🔁 Cycle {idx+1}: {' → '.join(cycle)}", expanded=(idx == 0)):
                    cycle_df = []
                    
                    for i in range(len(cycle)):
                        source = cycle[i]
                        target = cycle[(i + 1) % len(cycle)]
                        
                        if G.has_edge(source, target):
                            edge_data = G.edges[source, target]
                            cycle_df.append({
                                'From': G.nodes[source]['name'],
                                'To': G.nodes[target]['name'],
                                'Amount (₹ L)': f"{edge_data.get('amount', 0):.2f}",
                                'Type': edge_data.get('type', 'N/A'),
                                'Date': edge_data.get('date', 'N/A')
                            })
                    
                    if cycle_df:
                        st.dataframe(pd.DataFrame(cycle_df), use_container_width=True)
                        
                        # Calculate total circular flow
                        total_flow = sum(float(item['Amount (₹ L)'].replace('₹ ', '').strip()) for item in cycle_df)
                        st.warning(f"⚠️ Total circular flow: **₹ {total_flow:.2f} Lakhs**")
            
            # Cycle statistics
            st.markdown("---")
            st.subheader("Cycle Analysis Summary")
            
            cycle_lengths = [len(c) for c in suspicious_cycles]
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Cycles Detected", len(suspicious_cycles))
            
            with col2:
                st.metric("Average Cycle Length", f"{np.mean(cycle_lengths):.1f} entities")
            
            with col3:
                max_cycle = max(cycle_lengths)
                st.metric("Longest Cycle", f"{max_cycle} entities")
            
            # Cycle length distribution
            fig_hist = px.histogram(
                x=cycle_lengths,
                nbins=max(cycle_lengths) - min(cycle_lengths) + 1,
                title='Distribution of Cycle Lengths',
                labels={'x': 'Cycle Length (entities)', 'y': 'Count'},
                color_discrete_sequence=['#e74c3c']
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        
        else:
            st.success("✅ No circular trading patterns detected with current parameters!")
            st.info("Try lowering the minimum transaction amount threshold to detect smaller patterns.")
    
    with tab3:
        st.subheader("⚠️ High-Risk Entities")
        
        # Identify high-risk entities
        high_risk_threshold = 60
        high_risk_entities = df_entities[df_entities['Risk_Score'] > high_risk_threshold].copy()
        high_risk_entities = high_risk_entities.sort_values('Risk_Score', ascending=False)
        
        if len(high_risk_entities) > 0:
            st.warning(f"⚠️ {len(high_risk_entities)} entities flagged as high-risk")
            
            # Add connection count
            high_risk_entities['Outgoing_Transactions'] = high_risk_entities['Entity_ID'].apply(
                lambda x: G.out_degree(x) if x in G else 0
            )
            high_risk_entities['Incoming_Transactions'] = high_risk_entities['Entity_ID'].apply(
                lambda x: G.in_degree(x) if x in G else 0
            )
            high_risk_entities['Total_Flow_Lakhs'] = high_risk_entities['Entity_ID'].apply(
                lambda x: sum(G.edges[edge]['amount'] for edge in G.out_edges(x)) if x in G else 0
            )
            
            # Display high-risk entities
            display_cols = ['Name', 'Type', 'Risk_Score', 'Outgoing_Transactions', 
                          'Incoming_Transactions', 'Total_Flow_Lakhs']
            
            st.dataframe(
                high_risk_entities[display_cols].style.format({
                    'Risk_Score': '{:.1f}',
                    'Total_Flow_Lakhs': '₹ {:.2f} L'
                }).background_gradient(subset=['Risk_Score'], cmap='Reds'),
                use_container_width=True,
                hide_index=True
            )
            
            # Entity type distribution
            col1, col2 = st.columns(2)
            
            with col1:
                type_dist = high_risk_entities['Type'].value_counts().reset_index()
                type_dist.columns = ['Type', 'Count']
                
                fig_pie = px.pie(
                    type_dist,
                    values='Count',
                    names='Type',
                    title='High-Risk Entity Types',
                    color_discrete_sequence=px.colors.qualitative.Set2
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # Risk score distribution
                fig_hist = px.histogram(
                    high_risk_entities,
                    x='Risk_Score',
                    nbins=10,
                    title='Risk Score Distribution',
                    color_discrete_sequence=['#e74c3c']
                )
                st.plotly_chart(fig_hist, use_container_width=True)
        
        else:
            st.success("✅ No high-risk entities identified!")
    
    with tab4:
        st.subheader("📋 Detailed Transaction Analysis")
        
        # Suspicious transaction filters
        st.markdown("### Filter Suspicious Transactions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            min_suspicious_amount = st.slider(
                "Min Amount (₹ Lakhs)",
                min_value=0,
                max_value=500,
                value=50
            )
        
        with col2:
            entity_type_filter = st.multiselect(
                "Entity Types",
                ['Shell Company', 'Related Party', 'Operating Company', 'Vendor', 'Customer'],
                default=['Shell Company', 'Related Party']
            )
        
        with col3:
            transaction_type = st.selectbox(
                "Transaction Type",
                ["All", "NEFT", "RTGS", "Cheque", "UPI"]
            )
        
        # Filter transactions
        suspicious_txns = df_transactions[df_transactions['Amount_Lakhs'] >= min_suspicious_amount].copy()
        
        # Join with entity types
        suspicious_txns = suspicious_txns.merge(
            df_entities[['Entity_ID', 'Type']].rename(columns={'Entity_ID': 'Source', 'Type': 'Source_Type'}),
            left_on='Source',
            right_on='Source',
            how='left'
        )
        
        suspicious_txns = suspicious_txns.merge(
            df_entities[['Entity_ID', 'Type']].rename(columns={'Entity_ID': 'Target', 'Type': 'Target_Type'}),
            left_on='Target',
            right_on='Target',
            how='left'
        )
        
        # Filter by entity type
        if entity_type_filter:
            suspicious_txns = suspicious_txns[
                (suspicious_txns['Source_Type'].isin(entity_type_filter)) |
                (suspicious_txns['Target_Type'].isin(entity_type_filter))
            ]
        
        # Filter by transaction type
        if transaction_type != "All":
            suspicious_txns = suspicious_txns[suspicious_txns['Transaction_Type'] == transaction_type]
        
        # Sort by amount
        suspicious_txns = suspicious_txns.sort_values('Amount_Lakhs', ascending=False)
        
        st.dataframe(
            suspicious_txns.head(50).style.format({
                'Amount_Lakhs': '₹ {:.2f} L',
                'Date': '{:%Y-%m-%d}'
            }),
            use_container_width=True,
            hide_index=True
        )
        
        # Export
        csv = suspicious_txns.to_csv(index=False)
        st.download_button(
            label="📥 Download Suspicious Transactions",
            data=csv,
            file_name=f"fraud_alerts_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    # Overall fraud risk assessment
    st.markdown("---")
    st.subheader("🎯 Overall Fraud Risk Assessment")
    
    # Calculate composite fraud score
    fraud_indicators = {
        'Circular Patterns': len(suspicious_cycles) * 10,
        'High-Risk Entities': len(high_risk_entities) * 5,
        'Large Cash Flows': len(df_transactions[df_transactions['Amount_Lakhs'] > 200]) * 3,
        'Shell Company Activity': len(df_entities[df_entities['Type'] == 'Shell Company']) * 15
    }
    
    total_fraud_score = min(100, sum(fraud_indicators.values()))
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        if total_fraud_score > 70:
            st.error(f"🚨 HIGH FRAUD RISK: {total_fraud_score}/100")
        elif total_fraud_score > 40:
            st.warning(f"⚠️ MEDIUM FRAUD RISK: {total_fraud_score}/100")
        else:
            st.success(f"✅ LOW FRAUD RISK: {total_fraud_score}/100")
    
    with col2:
        # Gauge chart for fraud score
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=total_fraud_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Fraud Risk Score", 'font': {'size': 24}},
            delta={'reference': 50},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "red" if total_fraud_score > 70 else "orange" if total_fraud_score > 40 else "green"},
                'steps': [
                    {'range': [0, 40], 'color': "#e8f5e9"},
                    {'range': [40, 70], 'color': "#fff3e0"},
                    {'range': [70, 100], 'color': "#ffebee"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 70
                }
            }
        ))
        st.plotly_chart(fig_gauge, use_container_width=True)
    
    # Footer
    st.markdown("""
    ---
    **Note**: This analysis uses network graph algorithms to detect suspicious patterns.
    For accurate results, ensure all transaction data is uploaded in the Data Ingestion module.
    
    **Key Fraud Indicators:**
    - **Circular Trading**: Funds returning to origin through multiple entities
    - **Shell Companies**: Entities with high transaction volume but low substance
    - **Related Party**: Unusual transactions between related entities
    - **Timing Patterns**: Synchronized transactions indicating coordination
    
    **Regulatory Compliance**: As per RBI guidelines, banks must monitor for money laundering
    and fraudulent fund flows. Report suspicious patterns to compliance team.
    """)

if __name__ == "__main__":
    main()
