from main import Point, Line

class Cell:
    def __init__(self, window):
        self.has_left_wall, self.has_right_wall=True, True
        self.has_top_wall, self.has_bottom_wall=True, True
        self.__x1, self.__x2 = -1.0, -1.0
        self.__y1, self.__y2  = -1.0, -1.0
        self.__win=window

    def draw(self,x1,y1,x2,y2):
        self.__x1, self.__y1, self.__x2, self.__y2 = x1,y1,x2,y2
        
        topleftpoint = Point(min(self.__x1, self.__x2), min(self.__y1, self.__y2))
        toprightpoint = Point(max(self.__x1, self.__x2), min(self.__y1, self.__y2))
        botleftpoint = Point(min(self.__x1, self.__x2), max(self.__y1, self.__y2))
        botrightpoint = Point(max(self.__x1, self.__x2), max(self.__y1, self.__y2))

        if self.has_left_wall:
            left_line=Line(topleftpoint,botleftpoint)
            window.draw_line(left_line, window, "blue")
        
        if self.has_right_wall:
            right_line=Line(toprightpoint,botrightpoint)
            window.draw_line(right_line, window, "red")

        if self.has_bottom_wall:
            bot_line=Line(botleftpointpoint,botrightpoint)
            window.draw_line(bot_line, window, "green")

        if self.has_top_wall:
            top_line=Line(topleftpointpoint, toprightpoint)
            window.draw_line(top_line, window, "white")