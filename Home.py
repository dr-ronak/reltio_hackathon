import streamlit as st

# Streamlit app
st.set_page_config(
    page_title = "Home"
)

st.markdown(
    "<h1 style='font-size: 32px; color: green;'>Automated Data Extraction and Integration</h1>",
    unsafe_allow_html=True
)
st.sidebar.success("Select above option")

st.sidebar.image("logos/cog.png", width=200)
url = "https://www.cognizant.com/in/en"
st.sidebar.markdown(f"{url}")
st.sidebar.image("logos/reltio.png", width=200)
url = "https://www.reltio.com/sidebar."
st.sidebar.markdown(f"{url}")

def main():
    st.write('👨‍⚕️🩺 Welcome to Patient Doctor Management System 🩺👨‍⚕️')

    st.write('The project aims to:')
    st.write(':blue[Leverage Gen AI to efficiently extract and process data from scanned documents, enabling seamless data integration into Reltio via Streamlit Application]')
 
 
    st.header(':blue[Tech Titans - Team Members:]')
    st.markdown("""
    - **:red[Priyanka Hundalekar:]** GenAI Developer, Cognizant
    - **:red[Ronakkumar Panchal:]** GenAI and Knowledge Graph(neo4j) Data Scientist, Cognizant
    - **:red[Sarath E J:]** GenAI Developer, Cognizant
    - **:red[Anil Babu Ravulapalli:]** GenAI Developer, Cognizant
    """)
    
    st.write("I would like to thank :red[Abhijit Auddy and Sudipta Kundu] for their valuable guidance and support throughout Reltio Hackathon")
    st.image("logos/dp.png", width=200)


if __name__ == '__main__':
    main()