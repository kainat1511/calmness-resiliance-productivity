import streamlit as st

# App Title
st.title("Exercise 5: Staying Well")
st.write("""
This exercise helps you reflect on how to maintain your well-being, stay calm in adversity,
and plan for a balanced and peaceful life.
""")

# Section 1: Reflection on Achievements
st.header("1. Look Back and Feel Proud")
achievements = st.text_area("List some achievements you feel proud of from the recent past.")

# Section 2: Preparing for Future Problems
st.header("2. Preparing the Best Response to Future Problems")
future_response = st.text_area("How can you continue to stay well by preparing better responses to future problems?")

# Section 3: Calmness in Adversity
st.header("3. Remaining Calm in the Face of Adversity")
calmness_methods = st.text_area("What helps you remain calm when facing adversity?")

# Section 4: Helping and Mobilizing Support
st.header("4. Helping Each Other and Mobilizing Support")
support_plan = st.text_area("How can you help others and mobilize support in critical circumstances?")

# Section 5: Plan of Action
st.header("5. Preparing a Personal Action Plan for the Future")
action_plan = st.text_area(
    "Describe your plan of action to stay balanced — how will you manage your energy, time, and emotions?"
)

# Section 6: Self-Care and Burnout Prevention
st.header("6. Self-Care and Balance")
st.write("""
> Instead of working to exhaustion, take care of yourself and stay calm.  
> Taking care of yourself helps you stay aligned with your goals.
""")
self_care_activities = st.text_area(
    "List some self-care activities that help you recharge (e.g., spending time with family, going for a walk, enjoying your favorite meal, etc.)."
)

# Section 7: Triangle of Peace
st.header("7. Triangle of Peace")
st.write("Reflect on your personal 'Triangle of Peace' — the three key elements that bring you peace and stability in life.")
triangle_peace = st.text_input("List your three elements of peace (separated by commas):")

# Section 8: Reviewing Old Goals and Setting New Ones
st.header("8. Reviewing and Setting Goals")
old_goals = st.text_area("Review your previous personal goals that were not achieved during the workshops.")
new_goals = st.text_area("What new goals will you set to keep improving yourself?")

# Submit Button
if st.button("Submit Responses"):
    st.success("✅ Thank you for completing Exercise 5: Staying Well!")
    st.write("### Your Responses Summary")
    st.write("**Achievements:**", achievements)
    st.write("**Future Problem Responses:**", future_response)
    st.write("**Calmness Methods:**", calmness_methods)
    st.write("**Support Plan:**", support_plan)
    st.write("**Action Plan:**", action_plan)
    st.write("**Self-Care Activities:**", self_care_activities)
    st.write("**Triangle of Peace:**", triangle_peace)
    st.write("**Old Goals:**", old_goals)
    st.write("**New Goals:**", new_goals)

# Footer
st.markdown("---")
st.markdown("💡 *Remember: Staying well is a lifelong practice — care for yourself to continue caring for others.*")
