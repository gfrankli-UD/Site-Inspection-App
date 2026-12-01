from dataclasses import dataclass
from drafter import *

set_website_style("sakura")
add_website_css("""
button {
    border: 2px solid orange;
    padding: 12px;
    margin: 8px }
""")

@dataclass
class InspectionReport:
    project_name: str
    safety_score: int
    issue_description: str
    resolved: bool
    project_status: str
    status_description: str

@dataclass
class State:
    reports: list[InspectionReport]
    current_project: str
    total_inspections: int
    safety_alerts: int
    manager_notes: list
    
@route
def index(state: State)-> Page:
    """Shows the min dashboard of the Site Inspection Manager website
    Args:
        state: the current website state
    Returns:
        A page containing project information, safety alerts,
        inspection totals, and navigation buttons.
    """
    completed_projects = 0

    for report in state.reports:
        if report.resolved:
            completed_projects += 1
    return Page(state, [
        Header("Site Inspection Manager"),

        "-----",

        "Current Project: " + state.current_project,
    
        " ",

        "Total Inspections: " +
        str(state.total_inspections),
        
        " ",

        "Open Alerts: " +
        str(state.safety_alerts),
        
        " ",
        
        "Completed Projects: " + str(completed_projects),

        "-----",

        Button("New Inspection", "new_inspection"),
    
        " ",

        Button("View Reports", "view_reports"),
    
        " ",
    
        Button("Safety Alerts", "safety_alerts_page"),
    
        " ",
        
        Button("Project Status", "project_status"),
    
        " ",
        
        Button("Manager Notes", "manager_notes_page"),
    
        " ",
        
        Button("Statistics", "statistics"),

        " ",

        Button("Resolve Issue", "resolve_issue_page")
    ])

@route
def new_inspection(state: State):
    """Displays a form that allows the user to enter information
    for a new site inspection report.
    Args:
        state: The current website state
    Returns:
        A page containng inspection input fields and a submit button.
    """
    return Page(state, [
        Header("New Inspection"),

    "",

    "Project Name:",
    TextBox("project", ""),

    "",

    "Safety Score (0-100):",
    TextBox("score", ""),

    "",

    "Issue Description:",
    TextArea("issue"),

    "",

    "Hazard Present:",
    CheckBox("hazard"),

    "",

    Button("Submit Inspection", "submit_inspection"),

    "",

    Button("Home", "index")
    ])

@route
def submit_inspection(state: State, project: str, score: str, issue: str, hazard: bool):
    """Creates a new inspetion report using user input and updates
       inspection statistics stored in the website state.
    Args:
        state: The current website state.
        project: The name of the inspected project.
        score: The safety score entered by the user.
        issue: The description of the inspection issue.
        hazard: Whether a safety hazard was reported.
    Return:
        The updated home page after the inspection has been saved
    """
    if score == "":
        return Page(state, [
            Header("Invalid Safety Score"),
            "Safety score cannot be blank.",
            Button("Back", "new_inspection")
        ])

    if not score.isdigit():
        return Page(state, [
            Header("Invalid Safety Score"),
            "Safety score must contain only numbers.",
            Button("Back", "new_inspection")
        ])
    
    safety_score = int(score)

    if safety_score < 0 or safety_score > 100:
        return Page(state, [
            Header("Invalid Safety Score"),
            "Safety scores must be between 0 and 100.",
            Button("Back", "new_inspection")
        ])

    report = InspectionReport(project, safety_score, issue, False, "On Schedule", "No status updates.")

    state.reports.append(report)
    state.current_project = project
    state.total_inspections += 1

    if hazard:
        state.safety_alerts += 1

    return index(state)

@route
def view_reports(state: State):
    """Displays all inspection reports currently stored in the
       website state.
    Args:
        state: The current website state.
    Returns:
        A page listing all submitted inspection reports.
    """
    if len(state.reports) == 0:
        return Page(state, [
            Header("No Inspection Reports"),
            "There are currently no inspection reports saved.",
            "Please create an inspection before viewing reports.",
            Button("Home", "index")
        ])
    
    content = [
    Header("Inspection Reports"),

    "",

    "OPEN PROJECTS",

    "--------------------"
]

    for report in state.reports:

        if not report.resolved:

            content.append(
                "Project: " + report.project_name
            )

            content.append(
                "Score: " +
                str(report.safety_score)
            )

            content.append(
                "Issue: " +
                report.issue_description
            )

            content.append(
                "Status: Open"
            )

            content.append(
                "--------------------"
            )

    content.append("")

    content.append("COMPLETED PROJECTS")

    content.append("--------------------")

    for report in state.reports:

        if report.resolved:

            content.append(
                "Project: " +
                report.project_name
            )

            content.append(
                "Score: " +
                str(report.safety_score)
            )

            content.append(
                "Issue: " +
                 report.issue_description
            )

            content.append(
                "Status: Resolved"
            )

            content.append(
                "--------------------"
            )

    content.append(Button("Home", "index"))

    return Page(state, content)

@route
def safety_alerts_page(state: State):
    """Reviews all inspection reports and displays safety warnings
       for projects with low safety scores or unresolved issues.
    Args:
        state: The current website state.
    Returns:
        A page containing active safety alerts and warnings.
    """
    if len(state.reports) == 0:
        return Page(state, [
            Header("No Safety Alerts"),
            "There are currently no inspection reports available.",
            Button("Home", "index")
        ])

    content = ["Safety Alerts"]

    for report in state.reports:

        if report.safety_score < 70:
            content.append("Project: " + report.project_name)
            content.append("WARNING: Safety score below 70")
            content.append("Issue: " + report.issue_description)
            content.append("---------------------")

        if not report.resolved:
            content.append("Open Issue: " + report.issue_description)

    content.append(Button("Home", "index"))

    return Page(state, content)

@route
def project_status(state: State):
    """Displays the current project and an overall project status
        based on the number of active safety alerts.
    Args:
        state: The current website state.
    Returns:
        A page showing project status information.
    """
    if len(state.reports) == 0:
        return Page(state, [
            Header("No Project Information"),
            "No inspection reports have been created.",
            Button("Home", "index")
        ])

    content = [
        Header("Project Status")
    ]

    for report in state.reports:

        content.append("Project: " + report.project_name)
        content.append("Current Status: " +
                       report.project_status)

        content.append("Description: " +
                       report.status_description)

        content.append("---------------------")

    content.append(Button("Update Status",
                          "update_project_status_page"))

    content.append(Button("Home", "index"))

    return Page(state, content)

@route
def update_project_status_page(state: State) -> Page:
    """
    Allows a manager to update the status
    of a project.
    """

    return Page(state, [
        Header("Update Project Status"),

        "Project Name:",
        TextBox("project_name", " "),

        " ",

        "New Status:",
        SelectBox(
            "new_status",
            ["On Schedule",
             "Postponed",
             "Cancelled"]
        ),

        " ",

        "Status Description:",

        TextBox(
            "status_description",
            ""
        ),

        " ",

        Button(
            "Save Status",
            "update_project_status"
        ),

        Button("Home", "index")
    ])

@route
def update_project_status(
        state: State,
        project_name: str,
        new_status: str,
        status_description: str
        ) -> Page:
    """
    Updates a project's schedule status.
    """

    for report in state.reports:

        if report.project_name == project_name:

            report.project_status = new_status

            report.status_description = (
                status_description
            )

            return project_status(state)

    return Page(state, [
        Header("Project Not Found"),
        "The project could not be found.",
        Button("Back",
               "update_project_status_page")
    ])

@route
def manager_notes_page(state: State):
    """Displays a page where the manager can enter notes and
        observations about the project.
    Args:
        state: The current website state.
    Returns:
        A page containing a text area for entering manager notes.
    """
    return Page(state, [
        Header("Manager Notes"),

        "Project Name:",
        TextBox("project_name", ""),

        "Note:",
        TextBox("note_text", ""),

        Button("Save Note", "save_notes"),

        Button("View Notes", "view_notes"),

        Button("Home", "index")
    ])

@route
def save_notes(state: State, project_name: str, note_text: str) -> Page:
    """Saves manager notes into the website state.
    Args:
        state: The current website state.
        notes: The text entered by the manager.
    Returns:
        A page displaying the saved notes.
    """
    project_exists = False

    for report in state.reports:
        if report.project_name == project_name:
            project_exists = True

    if not project_exists:
        return Page(state, [
            Header("Error"),
            "Project does not exist.",
            Button("Back", "manager_notes_page")
        ])

    state.manager_notes.append([project_name, note_text])

    return Page(state, [
        Header("Note Saved"),
        "Project: " + project_name,
        "Note: " + note_text,
        Button("View Notes", "view_notes"),
        Button("Home", "index")
    ])

@route
def view_notes(state: State) -> Page:
    """
    Description:
        Displays all saved manager notes.

    Args:
        state: The current website state.

    Returns:
        A page containing all saved notes.
    """
    if len(state.manager_notes) == 0:
        return Page(state, [
            Header("No Manager Notes"),
            "There are currently no saved notes.",
            Button("Home", "index")
        ])

    content = [
        Header("Saved Manager Notes")
    ]

    for note in state.manager_notes:
        content.append("Project: " + note[0])
        content.append("")
        content.append("Manager Note:")
        content.append(note[1])
        content.append("")
        content.append("--------------------")
        content.append("")

    content.append(Button("Home", "index"))

    return Page(state, content)

@route
def statistics(state: State):
    """Calculates and displays inspection statistics such as
        total inspections, average safety score, and active alerts.
    Args:
        state: The current website state.
    Returns:
        A page displaying inspection statistics.
    """
    if len(state.reports) == 0:
        return Page(state, [
            Header("No Statistics Available"),
            "Please create at least one inspection report first.",
            Button("Home", "index")
        ])

    average = 0.0

    if len(state.reports) > 0:
        total = 0
        for report in state.reports:
            total += report.safety_score
        average = total / len(state.reports)

    return Page(state, [
            Header("Statistics"),

        "",

        "Total Inspections: " +
        str(state.total_inspections),

        "",

        "Average Safety Score: " +
        str(round(average, 1)),

        "",

        "Open Safety Alerts: " +
        str(state.safety_alerts),

        "",

        Button("Home", "index")
    ])

@route
def resolve_issue_page(state: State) -> Page:
    """Displays a page where the manager can enter the name of a project
       whose issue has been resolved.
    Args:
        state: The current website state.
    Return:
        A page containing a textbox and resolve button.
    """
    if len(state.reports) == 0:
        return Page(state, [
            Header("No Issues To Resolve"),
            "There are currently no inspection reports saved.",
            Button("Home", "index")
        ])

    return Page(state, [
        Header("Resolve Safety Issue"),

        "Enter Project Name:",

        TextBox("project_to_resolve", ""),

        Button("Resolve", "resolve_issue"),

        Button("Home", "index")
    ])

@route
def resolve_issue(state: State,
                  project_to_resolve: str) -> Page:
    """
    Description:
        Searches for a project and marks its issue as resolved.

    Args:
        state: The current website state.
        project_to_resolve: The project name entered by the user.

    Returns:
        The updated home page.
    """

    for report in state.reports:
        if report.project_name == project_to_resolve:
            if report.resolved == False:
                report.resolved = True
                report.project_status = "Completed"
                report.status_description = (
                "Project successfully completed."
                )
                if state.safety_alerts > 0:
                    state.safety_alerts -= 1
    return index(state)

start_server(State([], "", 0, 0, []))


