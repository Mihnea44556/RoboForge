import pygame

from roboforge.core.programming import ATOMIC_OPS, MAX_BLOCKS, OPS
from roboforge.ui import theme
from roboforge.ui.widgets import Button, Panel


def atomic_block(op="DRIVE"):
    return {"op": op, "power": 0.8, "duration": 1.0}


class ProgramView:
    VISIBLE_ROWS = 10

    def __init__(self, rect):
        x, y = rect.x + 20, rect.y + 24
        self.panels = [
            Panel(pygame.Rect(x, y, 250, 560), "Block palette"),
            Panel(pygame.Rect(x + 270, y, 540, 560), "Program"),
            Panel(pygame.Rect(x + 830, y, rect.width - 850, 560), "Block properties"),
        ]
        self.palette = {
            op: Button(pygame.Rect(x + 18, y + 64 + i * 50, 214, 38), op)
            for i, op in enumerate(OPS)
        }
        self.rows = [pygame.Rect(x + 288, y + 54 + i * 42, 504, 36) for i in range(self.VISIBLE_ROWS)]
        self.sequence = {
            action: Button(pygame.Rect(x + 288 + i * 101, y + 490, 95, 36), label)
            for i, (action, label) in enumerate([
                ("prev", "Page -"), ("next", "Page +"), ("up", "Move up"),
                ("down", "Move down"), ("delete", "Delete"),
            ])
        }
        self.properties = {
            action: Button(pygame.Rect(x + 848 + (i % 2) * 112, y + 130 + (i // 2) * 84, 105, 34), label)
            for i, (action, label) in enumerate([
                ("power-", "Power -"), ("power+", "Power +"),
                ("duration-", "Time -"), ("duration+", "Time +"),
            ])
        }
        self.conditional = {
            action: Button(pygame.Rect(x + 848 + (i % 2) * 112, y + 296 + (i // 2) * 42, 105, 34), label)
            for i, (action, label) in enumerate([
                ("distance-", "Range -"), ("distance+", "Range +"),
                ("then", "Edit THEN"), ("else", "Edit ELSE"), ("op", "Change op"),
            ])
        }
        self.font = pygame.font.Font(str(theme.FONT_BODY), 16)
        self.selected = None
        self.offset = 0
        self.branch = "then"
        self.active_index = None
        self.locked = False

    def reset_selection(self):
        self.selected = None
        self.offset = 0
        self.branch = "then"

    def _select(self, index):
        self.selected = index
        self.offset = index // self.VISIBLE_ROWS * self.VISIBLE_ROWS
        self.branch = "then"

    def _property_controls(self, conditional):
        return {**self.properties, **(self.conditional if conditional else {})}

    def handle_event(self, event, program):
        if self.locked:
            return False
        for op, button in self.palette.items():
            button.enabled = len(program) < MAX_BLOCKS
            if button.handle_event(event):
                block = atomic_block(op)
                if op == "IF_OBSTACLE":
                    block = {"op": op, "distance": 90, "then": atomic_block("TURN_LEFT"), "else": atomic_block()}
                program.append(block)
                self._select(len(program) - 1)
                return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, row in enumerate(self.rows, self.offset):
                if index < len(program) and row.collidepoint(event.pos):
                    self._select(index)
                    return False
        for action, button in self.sequence.items():
            if button.handle_event(event):
                return self._edit_sequence(action, program)
        if self.selected is None:
            return False
        block = program[self.selected]
        for action, button in self._property_controls(block["op"] == "IF_OBSTACLE").items():
            if button.handle_event(event):
                return self._edit_property(block, action)
        return False

    def _edit_sequence(self, action, program):
        if action in ("prev", "next"):
            last_page = max(0, len(program) - 1) // self.VISIBLE_ROWS * self.VISIBLE_ROWS
            delta = -self.VISIBLE_ROWS if action == "prev" else self.VISIBLE_ROWS
            self.offset = min(last_page, max(0, self.offset + delta))
            return False
        if self.selected is None:
            return False
        current = self.selected
        if action == "delete":
            del program[current]
            if program:
                self._select(min(current, len(program) - 1))
            else:
                self.reset_selection()
            return True
        target = current + (-1 if action == "up" else 1)
        if 0 <= target < len(program):
            program[current], program[target] = program[target], program[current]
            self._select(target)
            return True
        return False

    def _edit_property(self, block, action):
        conditional = block["op"] == "IF_OBSTACLE"
        atomic = block[self.branch] if conditional else block
        if action in ("then", "else"):
            self.branch = action
            return False
        if action == "op":
            atomic["op"] = ATOMIC_OPS[(ATOMIC_OPS.index(atomic["op"]) + 1) % len(ATOMIC_OPS)]
            return True
        field, direction = action[:-1], action[-1]
        low, high, increment = {"power": (0, 1, 0.05), "duration": (0.1, 3, 0.1), "distance": (10, 140, 5)}[field]
        target = block if field == "distance" else atomic
        delta = increment if direction == "+" else -increment
        target[field] = min(high, max(low, round(target[field] + delta, 2)))
        return True

    def _label(self, surface, text, pos):
        surface.blit(self.font.render(text, True, theme.TEXT_ON_BEIGE), pos)

    def draw(self, surface, program):
        for panel in self.panels:
            panel.draw(surface)
        for button in self.palette.values():
            button.enabled = not self.locked and len(program) < MAX_BLOCKS
            button.draw(surface)
        for button in self.sequence.values():
            button.enabled = not self.locked
            button.draw(surface)
        for index, row in enumerate(self.rows, self.offset):
            if index >= len(program):
                break
            block = program[index]
            color = theme.SECONDARY if index == self.active_index else theme.SELECTED_COLOR
            if index not in (self.active_index, self.selected):
                color = theme.BACKGROUND
            pygame.draw.rect(surface, color, row, border_radius=6)
            details = (
                f"{block['distance']:g} px" if block["op"] == "IF_OBSTACLE"
                else f"{block['power']:.2f} power   {block['duration']:.1f} s"
            )
            self._label(surface, f"{index + 1:02}  {block['op']}   {details}", (row.x + 10, row.y + 8))
        panel = self.panels[-1].rect
        if self.selected is None:
            self._label(surface, "Select a block to edit.", (panel.x + 18, panel.y + 65))
            return
        block = program[self.selected]
        conditional = block["op"] == "IF_OBSTACLE"
        atomic = block[self.branch] if conditional else block
        for button in self._property_controls(conditional).values():
            button.enabled = not self.locked
            button.draw(surface)
        x, y = panel.x + 18, panel.y
        self._label(surface, block["op"], (x, y + 58))
        self._label(surface, f"Power  {atomic['power']:.2f}", (x, y + 100))
        self._label(surface, f"Duration  {atomic['duration']:.1f} s", (x, y + 184))
        if conditional:
            self._label(surface, f"Range  {block['distance']:g} px", (x, y + 270))
            self._label(surface, f"{self.branch.upper()}  {atomic['op']}", (x, y + 430))
