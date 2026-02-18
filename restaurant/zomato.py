import streamlit as st
import pandas as pd
import plotly.express as px

# Load data function
def load_data():
    return pd.read_csv('menu.csv')

def main():
    st.title('Restaurant Menus and Comparisons')

    # Load the data
    df = load_data()

    # Using columns to split the layout
    col1, col2 = st.columns([2, 1])  # 2:1 ratio for the main panel to right panel

    with col1:
        # Dropdown to select a restaurant for ordering
        restaurant_choice = st.selectbox('Choose a restaurant to order:', df['Restaurant'])
        restaurant_data = df[df['Restaurant'] == restaurant_choice]
        
        # Display the menu for ordering from the selected restaurant
        if not restaurant_data.empty:
            menu = restaurant_data['Menu'].iloc[0]
            score = restaurant_data['Score'].iloc[0]
            menu_items = menu.split(", ")
            st.subheader("Order from {} (Rating: {:.2f})".format(restaurant_choice, score))
            
            # Track the last selected item and calculate total cost
            last_selected_item = None
            selected_items = {}
            total_cost = 0
            for item in menu_items:
                item_parts = item.split(' - ₹')
                if len(item_parts) == 2:
                    item_name, item_price = item_parts
                    is_selected = st.checkbox(f"{item_name} - ₹{item_price}", key=f"{restaurant_choice}_{item_name}")
                    if is_selected:
                        selected_items[item_name] = True
                        last_selected_item = item_name
                        total_cost += float(item_price)
                    else:
                        selected_items[item_name] = False
                else:
                    st.error(f"Item format error: {item}")

            if total_cost > 0:
                st.write(f"**Total Cost: ₹{total_cost:.2f}**")

    with col2:
        st.write("## Price and Rating Comparison")
        if last_selected_item:
            compare_items(col2, df, last_selected_item)

def compare_items(col, df, selected_item):
    comparison_data = {'Restaurant': [], 'Scaled Price': [], 'Rating': []}
    for index, row in df.iterrows():
        if selected_item in row['Menu']:
            name, menu, value, score = row['Restaurant'], row['Menu'], row['Value'], row['Score']
            for item in menu.split(", "):
                item_parts = item.split(' - ₹')
                if len(item_parts) == 2:
                    item_name, price = item_parts
                    if item_name == selected_item:
                        scaled_price = round(float(price) * value, 2)
                        comparison_data['Restaurant'].append(name)
                        comparison_data['Scaled Price'].append(scaled_price)
                        comparison_data['Rating'].append(score)

    comparison_df = pd.DataFrame(comparison_data)
    if not comparison_df.empty:
        fig = px.scatter(comparison_df, x='Scaled Price', y='Rating', text='Restaurant',
                         labels={"Scaled Price": "Price (₹)", "Rating": "Rating (out of 10)"},
                         title=f'Price vs. Rating Comparison for {selected_item}')
        fig.update_traces(textposition='top center')
        col.plotly_chart(fig)
    else:
        col.write("No data available for the selected item.")

if __name__ == '__main__':
    main()
