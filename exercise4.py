import streamlit as st

# App Title
st.title("Exercise 4: Teamwork for Well-Being")
st.write("""
This exercise helps you reflect on teamwork, social support, and stress management.
Please answer the following questions thoughtfully.
""")

# Section 1: Stress Source
st.header("1. Source of Stress")
stress_source = st.text_area("What was the source of stress for you last week?")

# Section 2: Pleasurable Activities
st.header("2. Pleasurable Activities")
activities_continued = st.radio(
    "Did you continue your pleasurable activities or give them up?",
    ["Continued them", "Gave them up", "Partially continued", "Not applicable"]
)

# Section 3: Social Support
st.header("3. Social Support Reflection")
social_support_thoughts = st.text_area("When you think about social support, what comes to your mind?")

# Section 4: Received Support
support_received_from = st.text_input("Whom did you receive social support from?")
support_type = st.text_area("What sort of support did they provide you in addressing your problem?")

# Section 5: Ways to Seek Support
st.header("4. Ways to Seek Support")
support_ways = st.text_area(
    "Write down as many ways of seeking support as you can think of. "
    "Be specific (e.g., instead of 'get support from friends', write 'ask a friend for advice about workload')."
)

# Submit Button
if st.button("Submit Responses"):
    st.success("✅ Thank you for sharing your responses!")
    st.write("### Your Answers Summary")
    st.write("**Source of Stress:**", stress_source)
    st.write("**Pleasurable Activities:**", activities_continued)
    st.write("**Social Support Thoughts:**", social_support_thoughts)
    st.write("**Support Received From:**", support_received_from)
    st.write("**Type of Support:**", support_type)
    st.write("**Ways to Seek Support:**", support_ways)

# Footer
st.markdown("---")
st.markdown("💡 *This reflective exercise aims to enhance awareness of teamwork and emotional well-being.*")
