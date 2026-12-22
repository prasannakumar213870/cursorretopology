bl_info = {
    "name": "Cursor Topology",
    "author": "Prasanna Kumar(with the help of CHATGPT",
    "version": (1, 0),
    "blender": (2, 80, 0),
    "location": "Properties > Object > Smart Topology",
    "description": "Enable cursor-based retopology",
    "category": "Object",
}










import bpy
import bmesh

# Define global variables to store cursor location
cursor_x = None
cursor_y = None
cursor_z = None

# Define a custom property group
class SmartTopologySettings(bpy.types.PropertyGroup):
    cursor_retopology: bpy.props.BoolProperty(
        name="Cursor retopology",
        description="Enable cursor-based retopology",
        default=False
    )

# Define a panel to display the custom properties
class OBJECT_PT_smart_topology_panel(bpy.types.Panel):
    bl_label = "Smart Topology"
    bl_idname = "OBJECT_PT_smart_topology_panel"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "object"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        settings = context.object.smart_topology_settings

        # Display the boolean property
        layout.prop(settings, "cursor_retopology")

# Function to perform retopology on the active object
def perform_retopology_on_active_object():
    global cursor_x, cursor_y, cursor_z
    
    # Get the cursor location
    cursor_location = bpy.context.scene.cursor.location
    current_x, current_y, current_z = cursor_location
    
    # Check if cursor location has changed
    if (current_x, current_y, current_z) == (cursor_x, cursor_y, cursor_z):
        return
    
    # Update cursor coordinates
    cursor_x, cursor_y, cursor_z = current_x, current_y, current_z

    # Get the active object
    obj = bpy.context.active_object
    if obj and obj.mode == 'EDIT':
        # Get the mesh data and BMesh
        mesh = obj.data
        bm = bmesh.from_edit_mesh(mesh)

        # Ensure we have a selection
        selected_verts = [v for v in bm.verts if v.select]
        if not selected_verts:
            raise ValueError("Please select a vertex in edit mode")

        # Get the first selected vertex (assuming only one vertex is selected)
        selected_vert = selected_verts[0]

        # Store the original active vertex for later re-selection
        active_vert = bm.select_history.active

        # Extrude the selected vertex
        extruded_geom = bmesh.ops.extrude_vert_indiv(bm, verts=[selected_vert])
        new_vert = extruded_geom['verts'][0]

        # Move the new vertex to the updated cursor location
        new_vert.co = cursor_location

        # Deselect all vertices
        for v in bm.verts:
            v.select = False

        # Select only the new extruded vertex
        new_vert.select = True

        # Ensure changes are reflected in the viewport
        bmesh.update_edit_mesh(mesh)

        # Set the newly extruded vertex as the active vertex
        bm.select_history.add(new_vert)
        bm.select_flush(True)
        bm.select_history.active = new_vert

        # Restore the original active vertex for selection continuity
        if active_vert:
            bm.select_history.active = active_vert

        # Ensure changes are reflected in the viewport
        bpy.ops.mesh.select_mode(type='VERT')
        bpy.ops.mesh.select_mode(type='FACE')

# Handler function to execute the retopology script based on the boolean property
@bpy.app.handlers.persistent
def handle_boolean_change(dummy):
    settings = bpy.context.object.smart_topology_settings
    if settings.cursor_retopology:
        # Perform retopology on the active object only
        perform_retopology_on_active_object()

# Register and unregister functions
def register():
    bpy.utils.register_class(SmartTopologySettings)
    bpy.types.Object.smart_topology_settings = bpy.props.PointerProperty(type=SmartTopologySettings)
    bpy.utils.register_class(OBJECT_PT_smart_topology_panel)
    bpy.app.handlers.depsgraph_update_post.append(handle_boolean_change)

def unregister():
    bpy.utils.unregister_class(SmartTopologySettings)
    del bpy.types.Object.smart_topology_settings
    bpy.utils.unregister_class(OBJECT_PT_smart_topology_panel)
    bpy.app.handlers.depsgraph_update_post.remove(handle_boolean_change)

# Run registration when executing the script
if __name__ == "__main__":
    register()
