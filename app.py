# app.py
import streamlit as st
from utils import build_prompt, call_llm, parse_json_safe

st.set_page_config(page_title="MarketMate — MSME Content Generator", layout="wide")
st.title("MarketMate — AI Content Generator for MSMEs")
st.markdown(
    "Generate Instagram captions, LinkedIn posts, and customer email drafts — fast.\n\n"
    "💡 **Note:** For demo safety, the app limits token usage to 400 per request."
)

with st.sidebar:
    st.header("Inputs")
    business_type = st.text_input("Business Type (e.g., Cafe, Boutique)", value="Cornerstone Café")
    offer = st.text_area("Offer / Message (e.g., 20% off this weekend)", value="Buy 1 get 1 free on lattes this weekend")
    tone = st.selectbox("Tone", ["Friendly", "Professional", "Persuasive", "Casual", "Premium"])
    max_tokens = st.slider("Max tokens for output (limited to 400 for demo)", 100, 1200, 400)
    temperature = st.slider("Temperature (creativity)", 0.0, 1.0, 0.6)

if st.button("Generate Content"):
    if not business_type or not offer:
        st.warning("Please enter business type and offer.")
    else:
        with st.spinner("Generating content from OpenAI API…"):
            prompt = build_prompt(business_type, offer, tone)
            result = call_llm(prompt, max_tokens=max_tokens, temperature=temperature)

        if "error" in result:
            st.error("LLM Error: " + result["error"])
        else:
            raw = result["raw"]
            parsed = parse_json_safe(raw)

            if "_raw" in parsed and "linkedin" not in parsed:
                st.error("Could not parse JSON. See raw output below.")
                st.code(raw)
            else:
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.subheader("LinkedIn Post")
                    linkedin_post = parsed.get("linkedin", {}).get("post", "")
                    linkedin_notes = parsed.get("linkedin", {}).get("notes", "")
                    st.text_area("LinkedIn", value=linkedin_post, height=240)
                    if linkedin_notes:
                        st.caption("Notes: " + linkedin_notes)
                    st.download_button("Download LinkedIn", linkedin_post, file_name="linkedin.txt")

                with col2:
                    st.subheader("Instagram")
                    insta_caption = parsed.get("instagram", {}).get("caption", "")
                    hashtags = parsed.get("instagram", {}).get("hashtags", [])
                    st.text_area("Instagram caption", value=insta_caption, height=240)
                    if hashtags:
                        st.write("Hashtags:", " ".join(hashtags))
                    st.download_button("Download Instagram", insta_caption, file_name="instagram.txt")

                with col3:
                    st.subheader("Email to customers")
                    email_subject = parsed.get("email", {}).get("subject", "")
                    email_body = parsed.get("email", {}).get("body", "")
                    st.text_input("Subject", value=email_subject)
                    st.text_area("Email body", value=email_body, height=240)
                    st.download_button("Download Email", email_subject + "\n\n" + email_body, file_name="email.txt")

            st.markdown("---")
            st.subheader("Raw model output")
            st.code(raw)
