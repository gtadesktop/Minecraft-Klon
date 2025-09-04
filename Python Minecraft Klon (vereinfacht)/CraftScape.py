from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random, json, time

app = Ursina()

window.fullscreen = True
window.exit_button.enabled = False
window.collider_counter.enabled = False
window.entity_counter.enabled = False
window.cog_button.enabled = False

Sky()

player = FirstPersonController()
player.collider = 'mesh'
player.position = (15, 1, 15)
player.mouse_sensitivity = Vec2(200, 200)

blocks = []
textures = [
    'assets/grass.png',
    'assets/stone.png',
    'assets/wood.png',
    'assets/coal.png'
]

selected_texture = 'assets/coal.png'
selected_block_type = 'normal'

def save_world():
    world_data = [
        {'x': b.x, 'y': b.y, 'z':b.z, 'texture': b.texture.name, 'type': b.block_type}
        for b in blocks
    ]
    with open('world.json', 'w') as f:
        json.dump(world_data, f)
    application.quit()

def load_world():
    global blocks
    for b in blocks:
        destroy(b)
    blocks = []
    try:
        with open('wordl.json', 'r') as f:
            world_data = json.load(f)
            for data in world_data:
                block = Entity(
                    position=(data['x'], data['y'], data['z']),
                    model='cube',
                    texture=data['texture'],
                    scale=1,
                    collider='mesh' if data['type'] != 'ghost' else None
                )
                block.block_type = data['type']
                blocks.append(block)
            player.postion = (15, 1, 15)
            mouse.locked = True
            hide_menu()
    except FileNotFoundError:
        print("Keine gespeicherte Welt gefunden.")

def create_new_world():
    global blocks
    for b in blocks:
        destroy(b)
    blocks = []
    with open('Create_New_World.json', 'r') as f:
        world_data = json.load(f)
        for data in world_data:
            random_texture = random.choice(textures)
            block = Entity(
                position=(data['x'], data['y'], data['z']),
                model='cube',
                texture=random_texture,
                scale=1,
                collider='mesh' if data['type'] != 'ghost' else None
            )
            block.block_type = data['type']
            blocks.append(block)
    player.position = (15, 1, 15)
    mouse.locked = True
    hide_menu()

def hide_menu():
    for button in menu_buttons:
        button.disable()
    code_input.disable()
    code_input.text = ""
    mouse.locked = True
    
def open_menu():
    global menu_buttons, code_input
    mouse.locked = False
    menu_buttons = [
        Button(text='Neue Welt erstellen', scale=(0.4, 0.1), y=0.2, on_click=create_new_world),
        Button(text='Welt laden', scale=(0.4, 0.1), y=0.1, on_click=load_world),
        Button(text='Beenden', scale=(0.4, 0.1), y=0, on_click=save_world)
    ]
    code_input = InputField(y=-0.1, scale=(0.4, 0.05))

code_active = False
code_timer = 0

def input(key):
    global selected_texture, selected_block_type, code_active, code_timer
    if key == 'escape':
        if menu_buttons and menu_buttons[0].enabled:
            hide_menu()
        else:
            open_menu()
    
    elif key == '1': selected_texture = 'assets/coal.png'
    elif key == '2': selected_texture = 'assets/grass.png'
    elif key == '3': selected_texture = 'assets/stone.png'
    elif key == '4': selected_texture = 'assets/wood.png'
    elif key == '5': selected_block_type = 'ghost' if selected_block_type != 'ghost' else 'normal'
    elif key == '6': selected_block_type = 'special' if selected_block_type != 'special' else 'normal'
    elif key == 'enter':
        if code_input.text == '774015384':
            code_active = True
            code_timer = time.time() + 10

    for block in blocks:
        if block.hovered:
            if key == "left mouse down":
                destroy(block)
                blocks.remove(block)
            if key == "right mouse down":
                new_block = Entity(
                    position=block.position + mouse.normal,
                    model='cube',
                    texture=selected_texture,
                    scale=1,
                    collider='mesh' if selected_block_type != 'ghost' else None
                )
                new_block.block_type = selected_block_type
                blocks.append(new_block)

def update():
    global code_active
    if player.y < 0:
        player.position = (15, 2, 15)
    if code_active and time.time() > code_timer:
        code_active = False
    
    for block in blocks:
        if block.block_type == 'special':
            block.collider = None if code_active else 'mesh'

mouse.traverse_target = scene
open_menu()
app.run()