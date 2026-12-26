# P1
def add_score(name, score, book=None):
    if book is None:
        book = {}
    book.setdefault(name, []).append(score)
    return book

def average(scores):
    return sum(scores) / len(scores) if scores else 0.0

def best_student(book):
    graded = [n for n in book if book[n]]
    if not graded:
        return None
    return max(graded, key=lambda n: average(book[n]))
