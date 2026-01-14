import pytest
from neo4j import Driver
from db_requests import fetch_nodes
from populations.school import TEST_STUDENTS

class TestFetchNodes:
    """Comprehensive test suite for fetch_nodes function."""

    # =========================================================================
    # BASIC FUNCTIONALITY TESTS
    # =========================================================================

    def test_fetch_all_students(self, driver):
        """Test basic fetch without filters."""
        r = fetch_nodes(driver, label="Student")
        assert len(r) == 4
        assert r[0]["l_name"] in [s[1] for s in TEST_STUDENTS]

    def test_fetch_nonexistent_label(self, driver):
        """Test fetching nodes with a label that doesn't exist."""
        r = fetch_nodes(driver, label="Cookie")
        assert r == [], f"Expected empty list, got {r}"

    def test_fetch_with_limit(self, driver):
        """Test limit parameter."""
        r = fetch_nodes(driver, label="Student", limit=2)
        assert len(r) == 2, f"Expected 2, got {len(r)}"

    def test_fetch_with_single_property(self, driver):
        """Test filtering by single property."""
        r = fetch_nodes(driver, label="Student", where_props={"f_name": "Alice"})
        assert len(r) == 1, f"Expected 1, got {len(r)}"
        assert r[0]["f_name"] == "Alice"

    def test_fetch_with_multiple_properties(self, driver):
        """Test filtering by multiple properties (AND logic)."""
        r = fetch_nodes(
            driver,
            label="Student",
            where_props={"f_name": "Alice", "l_name": "Smith"}
        )
        assert len(r) == 1
        assert r[0]["f_name"] == "Alice"
        assert r[0]["l_name"] == "Smith"

    # =========================================================================
    # SECURITY TESTS (SQL/CYPHER INJECTION)
    # =========================================================================

    def test_injection_label_with_delete(self, driver):
        """Test injection attempt via label with DELETE command."""
        with pytest.raises(ValueError, match="Invalid label"):
            fetch_nodes(driver, label="Student`; DELETE")

    def test_injection_label_with_backticks(self, driver):
        """Test injection with backticks."""
        with pytest.raises(ValueError, match="Invalid label"):
            fetch_nodes(driver, label="Student`) DETACH DELETE (n) //")

    def test_injection_label_with_quotes(self, driver):
        """Test injection with quotes."""
        with pytest.raises(ValueError, match="Invalid label"):
            fetch_nodes(driver, label="Student' OR '1'='1")

    def test_injection_label_with_semicolon(self, driver):
        """Test injection with semicolon."""
        with pytest.raises(ValueError, match="Invalid label"):
            fetch_nodes(driver, label="Student; DROP DATABASE")

    def test_injection_label_with_special_chars(self, driver):
        """Test injection with various special characters."""
        malicious_labels = [
            "Student$(echo hacked)",
            "Student|rm -rf",
            "Student<script>alert(1)</script>",
            "Student--comment",
            "Student/*comment*/",
            "Student\\nDELETE"
        ]
        for label in malicious_labels:
            with pytest.raises(ValueError):
                fetch_nodes(driver, label=label)

    def test_injection_property_key(self, driver):
        """Test injection via property key names."""
        with pytest.raises(ValueError, match="Invalid property"):
            fetch_nodes(
                driver,
                label="Student",
                where_props={"f_name'; DELETE (n) //": "Alice"}
            )

    def test_injection_property_value(self, driver):
        """Test that property VALUES don't cause injection (parameterized)."""
        # This should NOT raise an error - values should be safely parameterized
        r = fetch_nodes(
            driver,
            label="Student",
            where_props={"f_name": "Alice'; DELETE (n) //"}
        )
        # Should return empty list (no match) but not execute the DELETE
        assert r == []

        # Verify all students still exist
        all_students = fetch_nodes(driver, label="Student")
        assert len(all_students) == 4, "Injection executed! Students were deleted!"

    # =========================================================================
    # EDGE CASES - LABEL VALIDATION
    # =========================================================================

    def test_valid_label_with_underscore(self, driver):
        """Test that underscores in labels are allowed."""
        # Assuming you have a Student_Grade label in test data
        # If not, this tests the validation passes
        try:
            r = fetch_nodes(driver, label="Student_Grade")
            # Should not raise ValueError
        except ValueError:
            pytest.fail("Underscore should be allowed in labels")

    def test_valid_label_with_numbers(self, driver):
        """Test that numbers in labels are allowed."""
        try:
            r = fetch_nodes(driver, label="Level2Student")
            # Should not raise ValueError
        except ValueError:
            pytest.fail("Numbers should be allowed in labels")

    def test_empty_label(self, driver):
        """Test empty label string."""
        with pytest.raises(ValueError):
            fetch_nodes(driver, label="")

    def test_whitespace_only_label(self, driver):
        """Test label with only whitespace."""
        with pytest.raises(ValueError):
            fetch_nodes(driver, label="   ")

    def test_label_with_internal_spaces(self, driver):
        """Test label with spaces in the middle."""
        with pytest.raises(ValueError):
            fetch_nodes(driver, label="Student Grade")

    def test_none_label(self, driver):
        """Test None as label."""
        with pytest.raises((ValueError, AttributeError, TypeError)):
            fetch_nodes(driver, label=None)

    # =========================================================================
    # EDGE CASES - LIMIT
    # =========================================================================

    def test_limit_zero(self, driver):
        """Test limit=0 (should return empty list)."""
        with pytest.raises(ValueError):
            r = fetch_nodes(driver, label="Student", limit=0)

    def test_limit_negative(self, driver):
        """Test negative limit (Neo4j behavior: might error or return all)."""
        # Depending on your implementation, this might raise an error
        # or Neo4j might handle it
        with pytest.raises(ValueError):
            r = fetch_nodes(driver, label="Student", limit=-1)


    def test_limit_exceeds_total(self, driver):
        """Test limit larger than total nodes."""
        r = fetch_nodes(driver, label="Student", limit=100)
        assert len(r) == 4  # Only 4 students exist

    def test_limit_one(self, driver):
        """Test limit=1."""
        r = fetch_nodes(driver, label="Student", limit=1)
        assert len(r) == 1

    def test_limit_as_string(self, driver):
        """Test limit as string (type validation)."""
        # Should either convert or raise TypeError
        with pytest.raises((TypeError, ValueError)):
            fetch_nodes(driver, label="Student", limit="2")

    # =========================================================================
    # EDGE CASES - WHERE PROPERTIES
    # =========================================================================

    def test_where_empty_dict(self, driver):
        """Test empty where_props dict (should return all)."""
        r = fetch_nodes(driver, label="Student", where_props={})
        assert len(r) == 4  # Same as no filter

    def test_where_none(self, driver):
        """Test where_props=None."""
        r = fetch_nodes(driver, label="Student", where_props=None)
        assert len(r) == 4

    def test_where_nonexistent_property(self, driver):
        """Test filtering by property that doesn't exist on nodes."""
        r = fetch_nodes(driver, label="Student", where_props={"nonexistent_field": "value"})
        assert r == []

    def test_where_null_value(self, driver):
        """Test filtering by None/null value."""
        r = fetch_nodes(driver, label="Student", where_props={"optional_field": None})
        # Behavior depends on implementation - document it
        assert isinstance(r, list)

    def test_where_boolean_true(self, driver):
        """Test filtering by boolean True."""
        # Assuming students have an 'enrolled' boolean property
        r = fetch_nodes(driver, label="Student", where_props={"enrolled": True})
        assert isinstance(r, list)
        if r:
            assert r[0]["enrolled"] == True

    def test_where_boolean_false(self, driver):
        """Test filtering by boolean False."""
        r = fetch_nodes(driver, label="Student", where_props={"enrolled": False})
        assert isinstance(r, list)

    def test_where_integer_value(self, driver):
        """Test filtering by integer."""
        r = fetch_nodes(driver, label="Student", where_props={"age": 20})
        assert isinstance(r, list)
        if r:
            assert r[0]["age"] == 20

    def test_where_float_value(self, driver):
        """Test filtering by float."""
        r = fetch_nodes(driver, label="Student", where_props={"gpa": 3.5})
        assert isinstance(r, list)

    def test_where_empty_string(self, driver):
        """Test filtering by empty string."""
        r = fetch_nodes(driver, label="Student", where_props={"f_name": ""})
        assert r == []  # Unlikely to have empty name

    def test_where_unicode_value(self, driver):
        """Test filtering with unicode characters."""
        r = fetch_nodes(driver, label="Student", where_props={"f_name": "José"})
        assert isinstance(r, list)

    def test_where_special_chars_in_value(self, driver):
        """Test that special chars in VALUES are safe (parameterized)."""
        special_values = [
            "O'Brien",  # Apostrophe
            "Smith-Jones",  # Hyphen
            "Alice (AI)",  # Parentheses
            "Test@email.com",  # @ symbol
        ]
        for value in special_values:
            r = fetch_nodes(driver, label="Student", where_props={"f_name": value})
            assert isinstance(r, list)  # Should not crash

    def test_where_case_sensitivity(self, driver):
        """Test if property matching is case-sensitive."""
        r_lower = fetch_nodes(driver, label="Student", where_props={"f_name": "alice"})
        r_upper = fetch_nodes(driver, label="Student", where_props={"f_name": "Alice"})
        # Document whether Neo4j is case-sensitive (it is by default)
        # These should likely be different
        assert isinstance(r_lower, list)
        assert isinstance(r_upper, list)

    def test_where_property_with_underscore(self, driver):
        """Test property names with underscores."""
        r = fetch_nodes(driver, label="Student", where_props={"first_name": "Alice"})
        assert isinstance(r, list)

    # =========================================================================
    # EDGE CASES - COMBINED PARAMETERS
    # =========================================================================

    def test_where_and_limit_combined(self, driver):
        """Test where clause with limit."""
        r = fetch_nodes(
            driver,
            label="Student",
            where_props={"enrolled": True},
            limit=2
        )
        assert len(r) <= 2
        if r:
            assert r[0]["enrolled"] == True

    def test_limit_with_no_matches(self, driver):
        """Test limit when where clause matches nothing."""
        r = fetch_nodes(
            driver,
            label="Student",
            where_props={"f_name": "NonexistentName"},
            limit=10
        )
        assert r == []

    # =========================================================================
    # DATA TYPE EDGE CASES
    # =========================================================================

    def test_property_list_value(self, driver):
        """Test if list values are handled (Neo4j supports arrays)."""
        # This tests if your parameterization handles lists
        r = fetch_nodes(
            driver,
            label="Student",
            where_props={"courses": ["CS101", "CS102"]}
        )
        assert isinstance(r, list)

    # =========================================================================
    # RETURN VALUE TESTS
    # =========================================================================

    def test_return_type_is_list(self, driver):
        """Verify return type is always list."""
        r = fetch_nodes(driver, label="Student")
        assert isinstance(r, list)

    def test_return_contains_dicts(self, driver):
        """Verify list contains dictionaries."""
        r = fetch_nodes(driver, label="Student")
        if r:
            assert isinstance(r[0], dict)

    def test_return_dict_structure(self, driver):
        """Verify returned dicts have expected keys."""
        r = fetch_nodes(driver, label="Student")
        if r:
            # Check for expected properties
            assert "f_name" in r[0] or "l_name" in r[0]

    def test_all_nodes_returned_complete(self, driver):
        """Verify all properties are returned for each node."""
        r = fetch_nodes(driver, label="Student", limit=1)
        if r:
            node = r[0]
            # Check node has all expected fields
            expected_fields = ["f_name", "l_name"]  # Add your expected fields
            for field in expected_fields:
                assert field in node, f"Missing field: {field}"

    # =========================================================================
    # DATABASE STATE TESTS
    # =========================================================================

    def test_fetch_does_not_modify_database(self, driver):
        """Ensure fetch_nodes doesn't modify data."""
        # Get initial state
        initial = fetch_nodes(driver, label="Student")
        initial_count = len(initial)

        # Perform various fetches
        fetch_nodes(driver, label="Student", where_props={"f_name": "Alice"})
        fetch_nodes(driver, label="Student", limit=1)

        # Verify state unchanged
        final = fetch_nodes(driver, label="Student")
        assert len(final) == initial_count

    # =========================================================================
    # PERFORMANCE/STRESS TESTS
    # =========================================================================

    def test_large_limit(self, driver):
        """Test with very large limit."""
        r = fetch_nodes(driver, label="Student", limit=1_000_000)
        assert len(r) <= 1_000_000

    def test_many_properties_filter(self, driver):
        """Test filtering by many properties at once."""
        props = {
            f"field_{i}": f"value_{i}"
            for i in range(10)
        }
        # Should not crash, even if no matches
        r = fetch_nodes(driver, label="Student", where_props=props)
        assert isinstance(r, list)

    # =========================================================================
    # ERROR HANDLING TESTS
    # =========================================================================

    def test_database_connection_error(self, invalid_driver):
        """Test behavior with invalid driver."""
        with pytest.raises(Exception):  # Neo4jError or ConnectionError
            fetch_nodes(invalid_driver, label="Student")

    def test_malformed_query_recovery(self, driver):
        """Test that errors don't corrupt subsequent queries."""
        # Cause an error
        try:
            fetch_nodes(driver, label="Invalid`Label")
        except ValueError:
            pass

        # Verify next query works
        r = fetch_nodes(driver, label="Student")
        assert len(r) == 4

# =========================================================================
# FIXTURES
# =========================================================================

@pytest.fixture
def driver():
    """Provide a valid Neo4j driver with test data."""
    # Your existing driver setup
    from neo4j import GraphDatabase
    URI = "neo4j://localhost:7687"
    AUTH = ("neo4j" , "testTEST12345678")
    return GraphDatabase.driver(URI, auth=AUTH)
    pass

@pytest.fixture
def invalid_driver():
    """Provide an invalid/closed driver for error testing."""
    from neo4j import GraphDatabase
    driver = GraphDatabase.driver("bolt://invalid:7687")
    yield driver
    driver.close()
