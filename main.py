from tkinter import Tk, BOTH, Canvas
import random
import time

class Window:
    def __init__(self, w, h):
        self.running=False
        self.root_widget=Tk()
        self.root_widget.title("Maze Solver Root")
        self.root_widget.configure(bg="black")
        self.window=Canvas(self.root_widget, width=w, height=h,
            bg="black", highlightthickness=0, bd=0)
        self.window.pack()
        self.root_widget.protocol("WM_DELETE_WINDOW", self.close)

    def redraw(self):
        self.root_widget.update_idletasks()
        self.root_widget.update()

    def wait_for_close(self):
        self.running=True
        while self.running:
            self.redraw()

    def close(self):
        self.running=False
    
    def draw_line(self, line, fill_color):
        line.draw(self.window, fill_color)

class Point:
    def __init__(self, x,y):
        self.x, self.y = x,y
    
class Line:
    def __init__(self, p1, p2):
        self.p1, self.p2 = p1,p2

    def draw(self, canvas, fill_color):
        canvas.create_line(self.p1.x, self.p1.y, self.p2.x, self.p2.y, fill=fill_color, width=2)

class Cell:
    def __init__(self, window=None):
        self.has_left_wall, self.has_right_wall=True, True
        self.has_top_wall, self.has_bottom_wall=True, True
        self.visited=False
        self.__x1, self.__x2 = -1.0, -1.0
        self.__y1, self.__y2  = -1.0, -1.0
        self.__win=window

    def draw(self,x1,y1,x2,y2):
        self.__x1, self.__y1, self.__x2, self.__y2 = x1,y1,x2,y2
        if self.__win is None:
            return
        
        topleftpoint = Point(min(self.__x1, self.__x2), min(self.__y1, self.__y2))
        toprightpoint = Point(max(self.__x1, self.__x2), min(self.__y1, self.__y2))
        botleftpoint = Point(min(self.__x1, self.__x2), max(self.__y1, self.__y2))
        botrightpoint = Point(max(self.__x1, self.__x2), max(self.__y1, self.__y2))
        left_line=Line(topleftpoint,botleftpoint)
        right_line=Line(toprightpoint,botrightpoint)
        top_line=Line(topleftpoint, toprightpoint)
        bot_line=Line(botleftpoint,botrightpoint)

        if self.has_left_wall:
            self.__win.draw_line(left_line, "blue")
        else:
            self.__win.draw_line(left_line, "black")
        
        if self.has_right_wall:
            self.__win.draw_line(right_line, "red")
        else:
            self.__win.draw_line(right_line, "black")

        if self.has_bottom_wall:
            self.__win.draw_line(bot_line,  "green")
        else:
            self.__win.draw_line(bot_line, "black")

        if self.has_top_wall:
            self.__win.draw_line(top_line, "white")
        else:
            self.__win.draw_line(top_line, "black")

    def center(self):
        return Point((self.__x1+self.__x2)//2, (self.__y1+self.__y2)//2)

    def draw_move(self, to_cell, undo=False):
        if self.__win is None:
            return
        if not undo:
            color="red"
        else:
            color="gray"
        connecting_line=Line(self.center(), to_cell.center())
        self.__win.draw_line(connecting_line, color)

class Maze:
    def __init__(self,x1,y1,num_rows,num_cols,cell_size_x,cell_size_y: float,win=None, seed=None):
        self.x1,self.y1,self.num_rows,self.num_cols,self.cell_size_x,self.cell_size_y,self.win=x1,y1,num_rows,num_cols,cell_size_x,cell_size_y,win
        self.seed=seed
        if self.seed is not None:
            random.seed(seed)
        self.__cells=[]
        self.__create_cells()
        self.__break_entrance_and_exit()
        self.__break_walls_r(0, 0)
    
    def __create_cells(self):
        #top level is columns
        for column_number in range(self.num_cols):
            self.__cells.append([])
            for row_number in range(self.num_rows):
                self.__cells[-1].append(self.__draw_cell(column_number,row_number))
        
    def __draw_cell(self, col, row, cell=None):
        x1=self.x1+col*self.cell_size_x
        x2=self.x1+(col+1)*self.cell_size_x
        y1=self.y1+row*self.cell_size_y
        y2=self.y1+(row+1)*self.cell_size_y
        if cell is None:
            cell=Cell(self.win)
        cell.draw(x1,y1,x2,y2)
        self.__animate()
        return cell

    def __animate(self):
        if self.win is None:
            return
        self.win.redraw()
        time.sleep(0.05)

    def __reset_cells_visited(self):
        for column in self.__cells:
            for cell in column:
                cell.visited=False

    def __break_entrance_and_exit(self):
        entrance=self.__cells[0][0]
        exit_cell=self.__cells[-1][-1]
        entrance.has_top_wall=False
        exit_cell.has_bottom_wall=False
        self.__draw_cell(0, 0, entrance)
        self.__draw_cell(self.num_cols-1, self.num_rows-1, exit_cell)

    def __break_walls_r(self,col,row):
        stack=[(col, row)]
        self.__cells[col][row].visited=True
        while stack:
            col, row=stack[-1]
            directions=[]
            if col > 0 and not self.__cells[col-1][row].visited:
                directions.append(("left", col-1, row))
            if col < self.num_cols-1 and not self.__cells[col+1][row].visited:
                directions.append(("right", col+1, row))
            if row > 0 and not self.__cells[col][row-1].visited:
                directions.append(("top", col, row-1))
            if row < self.num_rows-1 and not self.__cells[col][row+1].visited:
                directions.append(("bottom", col, row+1))
            if not directions:
                stack.pop()
                continue
            direction, next_col, next_row=random.choice(directions)
            current=self.__cells[col][row]
            neighbor=self.__cells[next_col][next_row]
            if direction == "left":
                current.has_left_wall=False
                neighbor.has_right_wall=False
            elif direction == "right":
                current.has_right_wall=False
                neighbor.has_left_wall=False
            elif direction == "top":
                current.has_top_wall=False
                neighbor.has_bottom_wall=False
            else:
                current.has_bottom_wall=False
                neighbor.has_top_wall=False
            neighbor.visited=True
            self.__draw_cell(next_col, next_row, neighbor)
            stack.append((next_col, next_row))
        self.__reset_cells_visited()

    def solve(self):
        self.__reset_cells_visited()
        return self.__solve_r(0, 0)

    def __solve_r(self, col, row):
        self.__animate()
        current=self.__cells[col][row]
        current.visited=True
        if current is self.__cells[-1][-1]: #if you are at the goal cell
            return True
        moves=[
            (not current.has_left_wall, col-1, row),
            (not current.has_right_wall, col+1, row),
            (not current.has_top_wall, col, row-1),
            (not current.has_bottom_wall, col, row+1),
        ]
        for is_open, next_col, next_row in moves:
            if not is_open:
                continue
            if not (0 <= next_col < self.num_cols and 0 <= next_row < self.num_rows):
                continue
            neighbor=self.__cells[next_col][next_row]
            if neighbor.visited:
                continue
            current.draw_move(neighbor)
            if self.__solve_r(next_col, next_row):
                return True
            current.draw_move(neighbor, undo=True)
        return False
                        





    
def main():
    win = Window(800, 600)

    #draw line
    l1=Line(Point(0,0), Point(4,52))
    win.draw_line(l1,"purple")
    l2=Line(Point(7,90), Point(431, 6))
    win.draw_line(l2,"red")

    #draw cells
    c1=Cell(win)
    c1.draw(500, 44, 77, 29)
    c2=Cell(win)
    c2.draw(78, 90, 541, 77)

    c1.draw_move(c2)

    #draw maze
    maze=Maze(5,5,14,14,30,30,win)
    maze.solve()
    #close window
    win.wait_for_close()



    
if __name__ == "__main__":
    main()
