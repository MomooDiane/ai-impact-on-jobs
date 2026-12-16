"""Run with: python -m unittest -v test_dashboard.py"""
import json
import unittest

import pandas as pd
from streamlit.testing.v1 import AppTest

from analytics import (ROOT, read_data, filter_data, skill_summary, statistical_evidence,
    resolve_filter_selections, summarize_groups, automation_hiring, upskilling_by_automation)


class AnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = read_data()

    def test_source_totals_and_boundaries(self):
        self.assertEqual(self.frame.shape, (3000, 42))
        self.assertAlmostEqual(self.frame.AI_Replacement_Risk.mean(), 0.50291)
        self.assertEqual(self.frame.Risk_Group.value_counts().to_dict(), {"Low": 1007, "High": 1003, "Medium": 990})
        self.assertTrue(self.frame.loc[self.frame.AI_Replacement_Risk.eq(.35), "Risk_Group"].eq("Low").all())
        self.assertTrue(self.frame.loc[self.frame.AI_Replacement_Risk.eq(.65), "Risk_Group"].eq("Medium").all())

    def test_filter_intersection_and_empty_selection(self):
        result = filter_data(self.frame, {"Country": ["Canada"], "Industry": ["Finance"]})
        expected = self.frame.loc[self.frame.Country.eq("Canada") & self.frame.Industry.eq("Finance")]
        pd.testing.assert_frame_equal(result, expected)
        self.assertTrue(filter_data(self.frame, {"Country": []}).empty)

    def test_skills_are_multilabel_profile_counts(self):
        skills = skill_summary(self.frame)
        self.assertEqual(len(skills), 18)
        self.assertEqual(skills.Profiles.sum(), self.frame.Skill_Count.sum())
        self.assertTrue(skills.Share.between(0, 1).all())

    def test_recomputed_statistics_match_team(self):
        evidence = statistical_evidence(self.frame).set_index("Question")
        self.assertAlmostEqual(evidence.loc["AI risk by job title", "p-value"], .0163864272)
        self.assertAlmostEqual(evidence.loc["Automation vs hiring trend", "p-value"], .7135962297)
        self.assertAlmostEqual(evidence.loc["AI risk vs salary", "Statistic"], -.0067143723)

    def test_multiple_test_sensitivity_and_effect_magnitude(self):
        result = statistical_evidence(self.frame).set_index("Question")
        occupation = result.loc["AI risk by job title"]
        self.assertAlmostEqual(occupation['Effect size'], .011452, places=6)
        self.assertAlmostEqual(occupation['Bonferroni p (six tests)'], .0983185632)
        self.assertAlmostEqual(occupation['Holm p (six tests)'], .0983185632)
        self.assertTrue(result['Holm p (six tests)'].ge(result['p-value']).all())

    def test_blank_ui_filters_mean_all_and_canada_groups_are_small(self):
        selections = resolve_filter_selections(self.frame, {'Country': [], 'Industry': []})
        self.assertEqual(len(filter_data(self.frame, selections)), 3000)
        canada = filter_data(self.frame, {'Country': ['Canada']})
        self.assertEqual(len(canada), 285)
        groups = summarize_groups(canada, 'Job_Title')
        self.assertTrue(groups.Profiles.lt(30).all())
        self.assertTrue(groups.Risk_Q1.le(groups.Risk_Q3).all())

    def test_composition_rates_omit_empty_groups(self):
        only_low = self.frame.loc[self.frame.Automation_Level.eq('Low')]
        hiring = automation_hiring(only_low)
        self.assertEqual(hiring.Automation_Level.unique().tolist(), ['Low'])
        self.assertAlmostEqual(hiring.Share.sum(), 1)
        up = upskilling_by_automation(only_low)
        self.assertEqual(len(up), 1)
        self.assertAlmostEqual(up.iloc[0].Share, 495/1037)


class DashboardTests(unittest.TestCase):
    def app(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        self.assertFalse(at.exception)
        return at

    def go(self, at, page):
        labels = {'Explore profiles': 'Profiles', 'Skills & upskilling': 'Skills', 'Test the evidence': 'Evidence'}
        at.session_state['navigation_v3'] = labels.get(page, page)
        return at

    def test_canada_warning_and_filter_persistence_across_fixed_evidence(self):
        at = self.app()
        self.go(at, 'Explore profiles').run()
        at.multiselect(key='selection_Country').set_value(['Canada']).run()
        self.assertTrue(any('20 of 20 groups' in item.value for item in at.warning))
        self.assertIn('285', '\n'.join(m.value for m in at.markdown))
        at.checkbox(key='hide_small').check().run()
        self.assertTrue(any('No groups remain' in item.value for item in at.info))
        self.go(at, 'Test the evidence').run()
        self.assertEqual(len(at.sidebar.multiselect), 0)
        self.go(at, 'Explore profiles').run()
        self.assertEqual(at.multiselect(key='selection_Country').value, ['Canada'])
        at.sidebar.button(key='reset').click().run()
        self.assertEqual(at.multiselect(key='selection_Country').value, [])

    def test_navigation_all_chart_views_and_signed_importance(self):
        at = self.app()
        for page in ['Explore profiles', 'Skills & upskilling', 'Test the evidence', 'Methods & data']:
            self.go(at, page).run()
            self.assertFalse(at.exception, page)
            if page == 'Explore profiles':
                for view in ['Relationships', 'Salary distributions', 'Group comparisons']:
                    at.segmented_control(key='explore_view').set_value(view).run()
                    self.assertFalse(at.exception, view)
            if page == 'Test the evidence':
                for task in ['Risk regression', 'Hiring classification', 'Feature importance', 'Clustering (appendix)', 'Statistics']:
                    at.selectbox(key='evidence_task').set_value(task).run()
                    self.assertFalse(at.exception, task)
                    if task == 'Feature importance':
                        spec = json.loads(at.get('plotly_chart')[0].proto.spec)
                        self.assertEqual(len(spec['data'][0]['y']), 12)
                        self.assertIn('Years Experience', spec['data'][0]['y'])
                        self.assertIn('Skill Leadership', spec['data'][0]['y'])
                        self.assertEqual(at.dataframe[-1].value.shape, (36, 3))
                        self.assertLess(spec['layout']['xaxis']['range'][0], 0)
                        self.assertGreater(spec['layout']['xaxis']['range'][1], 0)
                        self.assertTrue(any('9 of 36' in item.value for item in at.caption))
                        at.selectbox(key='importance_direction').set_value('Negative importance').run()
                        self.assertFalse(at.exception)

    def test_data_search_column_selection_and_empty_matches(self):
        at = self.app()
        self.go(at, 'Methods & data').run()
        at.multiselect(key='selection_Country').set_value(['Canada']).run()
        at.text_input(key='data_search').set_value('Python').run()
        expected = read_data().query("Country == 'Canada'")
        expected = expected.loc[expected.Required_Skills.str.contains('Python')]
        at.multiselect(key='data_columns').set_value(['Country', 'Required_Skills']).run()
        self.assertEqual(at.dataframe[-1].value.shape, (len(expected), 2))
        at.text_input(key='data_search').set_value('there-is-no-such-occupation').run()
        self.assertFalse(at.exception)
        self.assertTrue(at.dataframe[-1].value.empty)
        at.multiselect(key='data_columns').set_value([]).run()
        self.assertFalse(at.exception)
        self.assertTrue(any('Choose at least one column' in item.value for item in at.info))

    def test_compact_views_preserve_complete_data(self):
        at = self.app()
        self.assertEqual([tab.label for tab in at.get('tab')], ['Overview', 'Profiles', 'Skills', 'Evidence', 'Methods & data'])
        self.go(at, 'Explore profiles').run()
        spec = json.loads(at.get('plotly_chart')[0].proto.spec)
        self.assertEqual(len(spec['data'][1]['y']), 8)
        self.assertEqual(len(at.dataframe[0].value), 20)
        at.selectbox(key='group_page').set_value(2).run()
        spec = json.loads(at.get('plotly_chart')[0].proto.spec)
        self.assertEqual(len(spec['data'][1]['y']), 4)
        self.go(at, 'Skills & upskilling').run()
        at.segmented_control(key='skills_view').set_value('Upskilling flags').run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.dataframe[0].value), 3)
        self.go(at, 'Test the evidence').run()
        at.segmented_control(key='statistics_view').set_value('Correlations').run()
        self.assertEqual(at.dataframe[0].value.shape, (8, 8))
        at.segmented_control(key='statistics_view').set_value('Statistical tests').run()
        at.checkbox(key='adjust_p').check().run()
        self.assertIn('Holm p (six tests)', at.dataframe[0].value.columns)
        at.selectbox(key='evidence_task').set_value('Feature importance').run()
        at.selectbox(key='importance_direction').set_value('All 36 features').run()
        at.selectbox(key='importance_page').set_value(2).run()
        self.assertEqual(at.dataframe[-1].value.shape, (36, 3))
        self.go(at, 'Methods & data').run()
        for view in ['Sources', 'Model details', 'Composition', 'Data browser']:
            at.segmented_control(key='methods_view').set_value(view).run()
            self.assertFalse(at.exception, view)


if __name__ == "__main__":
    unittest.main()
