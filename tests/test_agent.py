import pytest
from ckan.plugins import toolkit

from ckanext.attribution.model.crud import AgentQuery


@pytest.mark.ckan_config('ckan.plugins', 'attribution')
@pytest.mark.usefixtures('clean_db', 'with_plugins', 'with_request_context')
def test_external_id_belongs_to_one_agent():
    """
    Reject duplicate IDs without blocking edits to the original contributor.
    """
    person = {'agent_type': 'person', 'given_names': 'Alex', 'family_name': 'Smith'}
    identifier = {'external_id': '0000-0000-0000-0001', 'external_id_scheme': 'orcid'}
    owner = AgentQuery.create(**person, **identifier)
    other = AgentQuery.create(**person)

    with pytest.raises(toolkit.ValidationError) as error:
        AgentQuery.validate({**person, **identifier})
    assert 'external_id' in error.value.error_dict

    with pytest.raises(toolkit.ValidationError):
        AgentQuery.validate({'id': other.id, **identifier})

    edited = AgentQuery.validate({'id': owner.id, 'given_names': 'Alexandra'})
    assert edited['external_id'] == identifier['external_id']
    assert AgentQuery.read_external_id(identifier['external_id']).id == owner.id
