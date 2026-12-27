import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(
    page_title="AHP Material Selection",
    page_icon="🏗️",
    layout="wide"
)

st.title("AHP-Based Sustainable Material Selection")

st.write(
    "Decision Support Tool for Selecting Sustainable "
    "Construction Materials Using AHP."
)

st.header("1. Select Evaluation Criteria")

criteria = [
    "Cost",
    "Embodied Carbon",
    "Waste Generation"
]

selected_criteria = st.multiselect(
    "Choose the criteria for evaluation:",
    criteria,
    default=criteria
)

st.header("2. Select Material Alternatives")

materials = st.multiselect(
    "Choose construction materials:",
    [
        "Common Brick",
        "Fly Ash Brick",
        "AAC Block"
    ],
    default=[
        "Common Brick",
        "Fly Ash Brick",
        "AAC Block"
    ]
)

st.write("### Your Selection")

st.write("**Criteria:**", selected_criteria)
st.write("**Materials:**", materials)
st.header("3. Criteria Pairwise Comparison")

st.write(
    "Compare the importance of each criterion "
    "using Saaty's 1–9 scale."
)

saaty_options = {
    "1 - Equal importance": 1,
    "3 - Moderate importance": 3,
    "5 - Strong importance": 5,
    "7 - Very strong importance": 7,
    "9 - Extreme importance": 9
}

if len(selected_criteria) >= 2:

    criteria_comparisons = {}

    for i in range(len(selected_criteria)):
        for j in range(i + 1, len(selected_criteria)):

            first = selected_criteria[i]
            second = selected_criteria[j]

            choice = st.selectbox(
                f"How important is {first} compared to {second}?",
                list(saaty_options.keys()),
                key=f"criteria_{i}_{j}"
            )

            criteria_comparisons[(first, second)] = (
                saaty_options[choice]
            )

    st.write("### Your Criteria Preferences")
    st.write(criteria_comparisons)

else:
    st.warning("Please select at least two criteria.")
st.header("4. Criteria Comparison Matrix")

if len(selected_criteria) >= 2:

    n = len(selected_criteria)

    criteria_matrix = np.ones((n, n))

    for (first, second), value in criteria_comparisons.items():

        i = selected_criteria.index(first)
        j = selected_criteria.index(second)

        criteria_matrix[i, j] = value
        criteria_matrix[j, i] = 1 / value

    criteria_df = pd.DataFrame(
        criteria_matrix,
        index=selected_criteria,
        columns=selected_criteria
    )

    st.write("### Pairwise Comparison Matrix")
    st.dataframe(criteria_df)

else:
    st.info("Select at least two criteria to generate the matrix.")

st.header("5. Criteria Priority Weights")

if len(selected_criteria) >= 2:

    column_sums = np.sum(criteria_matrix, axis=0)

    normalized_matrix = criteria_matrix / column_sums

    criteria_weights = np.mean(
        normalized_matrix,
        axis=1
    )

    weights_df = pd.DataFrame({
        "Criteria": selected_criteria,
        "Priority Weight": criteria_weights,
        "Weight (%)": criteria_weights * 100
    })

    st.write("### Calculated Criteria Weights")

    st.dataframe(
        weights_df.style.format({
            "Priority Weight": "{:.4f}",
            "Weight (%)": "{:.2f}%"
        }),
        hide_index=True
    )

    st.write(
        "**Total Weight:**",
        f"{np.sum(criteria_weights) * 100:.2f}%"
    )

st.header("7. Compare Construction Materials")

alternative_scale = {
    "1/9 - Second extremely preferred": 1/9,
    "1/7 - Second very strongly preferred": 1/7,
    "1/5 - Second strongly preferred": 1/5,
    "1/3 - Second moderately preferred": 1/3,
    "1 - Equal preference": 1,
    "3 - First moderately preferred": 3,
    "5 - First strongly preferred": 5,
    "7 - First very strongly preferred": 7,
    "9 - First extremely preferred": 9
}

alternative_comparisons = {}

if len(selected_criteria) >= 2 and len(materials) >= 2:

    for criterion in selected_criteria:

        st.subheader(f"Comparisons based on {criterion}")

        for i in range(len(materials)):
            for j in range(i + 1, len(materials)):

                first = materials[i]
                second = materials[j]

                choice = st.selectbox(
                    f"{first} compared with {second}",
                    list(alternative_scale.keys()),
                    key=f"alt_{criterion}_{i}_{j}"
                )

                alternative_comparisons[
                    (criterion, first, second)
                ] = alternative_scale[choice]

else:
    st.info(
        "Select at least two criteria and two materials "
        "to continue."
    )

st.header("8. Alternative Comparison Matrices")

alternative_matrices = {}

if len(selected_criteria) >= 2 and len(materials) >= 2:

    for criterion in selected_criteria:

        n = len(materials)
        matrix = np.ones((n, n))

        for i in range(n):
            for j in range(i + 1, n):

                first = materials[i]
                second = materials[j]

                value = alternative_comparisons[
                    (criterion, first, second)
                ]

                matrix[i, j] = value
                matrix[j, i] = 1 / value

        alternative_matrices[criterion] = matrix

        matrix_df = pd.DataFrame(
            matrix,
            index=materials,
            columns=materials
        )

        st.write(f"**{criterion} Comparison Matrix**")
        st.dataframe(matrix_df)

st.header("9. Alternative Priority Weights")

material_weights = {}

if alternative_matrices:

    for criterion, matrix in alternative_matrices.items():

        normalized = matrix / np.sum(matrix, axis=0)

        local_weights = np.mean(normalized, axis=1)

        material_weights[criterion] = local_weights

        weight_df = pd.DataFrame({
            "Material": materials,
            "Priority Weight": local_weights,
            "Weight (%)": local_weights * 100
        })

        st.write(f"**Weights based on {criterion}**")

        st.dataframe(
            weight_df.style.format({
                "Priority Weight": "{:.4f}",
                "Weight (%)": "{:.2f}%"
            }),
            hide_index=True
        )

st.header("10. Alternative Consistency Check")

if alternative_matrices:

    for criterion, matrix in alternative_matrices.items():

        CI_alt, CR_alt = calculate_consistency(matrix)

        st.write(f"**{criterion}**")
        st.write(f"CI: {CI_alt:.4f}")
        st.write(f"CR: {CR_alt:.4f}")

        if CR_alt <= 0.10:
            st.success("Acceptable consistency")
        else:
            st.warning("Please review these comparisons.")

st.header("11. Final Material Ranking")

if material_weights and len(selected_criteria) >= 2:

    ranking_scores = np.zeros(len(materials))

    for i, criterion in enumerate(selected_criteria):

        ranking_scores += (
            criteria_weights[i] *
            material_weights[criterion]
        )

    ranking_df = pd.DataFrame({
        "Material": materials,
        "Final AHP Score": ranking_scores,
        "Score (%)": ranking_scores * 100
    })

    ranking_df = ranking_df.sort_values(
        by="Final AHP Score",
        ascending=False
    ).reset_index(drop=True)

    ranking_df.insert(
        0,
        "Rank",
        range(1, len(ranking_df) + 1)
    )

    st.dataframe(
        ranking_df.style.format({
            "Final AHP Score": "{:.4f}",
            "Score (%)": "{:.2f}%"
        }),
        hide_index=True
    )

    st.success(
        f"Highest-ranked material: "
        f"{ranking_df.iloc[0]['Material']}"
    )

st.header("12. Graphical Results")

if material_weights:

    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.bar(
        ranking_df["Material"],
        ranking_df["Final AHP Score"]
    )

    ax.set_title("Final AHP Material Ranking")
    ax.set_xlabel("Construction Materials")
    ax.set_ylabel("Final AHP Score")

    plt.xticks(rotation=20)
    plt.tight_layout()

    st.pyplot(fig)

    fig2, ax2 = plt.subplots(figsize=(9, 5))

    weight_values = criteria_weights * 100

    ax2.bar(selected_criteria, weight_values)

    ax2.set_title("Criteria Priority Weights")
    ax2.set_ylabel("Weight (%)")

    plt.xticks(rotation=20)
    plt.tight_layout()

    st.pyplot(fig2)

st.header("13. Download AHP Report")

if material_weights:

    import io

    excel_file = io.BytesIO()

    with pd.ExcelWriter(
        excel_file,
        engine="openpyxl"
    ) as writer:

        criteria_df.to_excel(
            writer,
            sheet_name="Criteria Matrix"
        )

        weights_df.to_excel(
            writer,
            sheet_name="Criteria Weights",
            index=False
        )

        ranking_df.to_excel(
            writer,
            sheet_name="Final Ranking",
            index=False
        )

        for criterion, matrix in alternative_matrices.items():

            safe_name = criterion[:25]

            matrix_df = pd.DataFrame(
                matrix,
                index=materials,
                columns=materials
            )

            matrix_df.to_excel(
                writer,
                sheet_name=f"{safe_name} Matrix"
            )

            local_df = pd.DataFrame({
                "Material": materials,
                "Priority Weight": material_weights[criterion]
            })

            local_df.to_excel(
                writer,
                sheet_name=f"{safe_name} Weights",
                index=False
            )

    st.download_button(
        label="Download AHP Results (Excel)",
        data=excel_file.getvalue(),
        file_name="AHP_Material_Selection_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


