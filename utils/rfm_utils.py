
import pandas as pd

def getDataFrame(df, startDate, endDate, tIDColName="ID", tDateColName="Date", tAmountColName="Amount"):
    '''
    Process the input data frame of transaction records so that the data frame can be ready for RFM scoring.
    
    Arguments:
    df - A data frame of transaction records with customer ID, dates, and the amount of money of each transaction
    startDate - the start date of transaction, the records that happened after the start date will be kept
    endDate - the end date of transaction, the records that happened after the end date will be removed. It works with the start date to set a time scope
    tIDColName - the column name which contains customer IDs in the input data frame
    tDateColName - the column name which contains transaction dates in the input data frame
    tAmountColName - the column name which contains the amount of money of each transaction in the input data frame
    
    Return Value:
    Returns a new data frame with three new columns of "Recency", "Frequency", and "Monetary". 
    The number in "Recency" is the quantity of days from the most recent transaction of a customer to the endDate; 
    The number in the "Frequency" is the quantity of transactions of a customer during the period from startDate to endDate; 
    The number in the "Monetary" is the average amount of money per transaction of a customer during that period.
    '''
    
    # Convert date columns to datetime
    df[tDateColName] = pd.to_datetime(df[tDateColName])
    startDate = pd.to_datetime(startDate)
    endDate = pd.to_datetime(endDate)
    
    # Filter transactions between startDate and endDate
    df = df[(df[tDateColName] >= startDate) & (df[tDateColName] <= endDate)]
    
    # Remove duplicate customer IDs, keeping the most recent transaction
    df = df.sort_values(by=tDateColName, ascending=False)
    newdf = df.drop_duplicates(subset=tIDColName)
    
    # Calculate Recency
    newdf['Recency'] = (endDate - newdf[tDateColName]).dt.days
    
    # Calculate Frequency
    frequency = df.groupby(tIDColName).size().reset_index(name='Frequency')
    newdf = newdf.merge(frequency, on=tIDColName)
    
    # Calculate Monetary
    monetary = df.groupby(tIDColName)[tAmountColName].sum().reset_index(name='TotalAmount')
    newdf = newdf.merge(monetary, on=tIDColName)
    newdf['Monetary'] = newdf['TotalAmount'] / newdf['Frequency']
    
    return newdf[[tIDColName, 'Recency', 'Frequency', 'Monetary']]

def scoring(df, column, r=5):
    '''
    A function to be invoked by the getIndependentScore function to score a column (Recency, Frequency, or Monetary) by dividing the sorted values into r quantile-like bins.
    
    Arguments:
    df - A data frame to be scored
    column - The column to be scored
    r - The highest point of the score
    
    Return Value:
    Returns a list of scores for the specified column.
    '''
    
    df = df.sort_values(by=column, ascending=(column == 'Recency'))
    len_df = len(df)
    score = [0] * len_df
    nr = len_df // r
    
    values = df[column].to_numpy()
    start = 0
    for i in range(r):
        # Target boundary for this bin; never move backwards past the previous bin's end
        end = max((i + 1) * nr if i < r - 1 else len_df, start)

        # Ensure customers with the same value receive the same score:
        # push the boundary forward past any ties, and start the next bin from here.
        # (The old version extended the ties but the next bin restarted at i * nr
        #  and overwrote them, so tied customers could still get different scores.)
        while 0 < end < len_df and values[end] == values[end - 1]:
            end += 1

        score[start:end] = [r - i] * (end - start)
        start = end

    return score

def getIndependentScore(df, r=5, f=5, m=5):
    '''
    Scoring the Recency, Frequency, and Monetary in r, f, and m in aliquots independently.
    
    Arguments:
    df - A data frame returned by the function of getDataFrame
    r - The highest point of Recency
    f - The highest point of Frequency
    m - The highest point of Monetary
    
    Return Value:
    Returns a new data frame with four new columns of "R_Score", "F_Score", "M_Score", and "Total_Score".
    '''
    
    if r <= 0 or f <= 0 or m <= 0:
        return
    
    df = df.copy()
    
    # Score Recency
    df = df.sort_values(by=['Recency', 'Frequency', 'Monetary'], ascending=[True, False, False])
    df['R_Score'] = scoring(df, 'Recency', r)
    
    # Score Frequency
    df = df.sort_values(by=['Frequency', 'Recency', 'Monetary'], ascending=[False, True, False])
    df['F_Score'] = scoring(df, 'Frequency', f)
    
    # Score Monetary
    df = df.sort_values(by=['Monetary', 'Recency', 'Frequency'], ascending=[False, True, False])
    df['M_Score'] = scoring(df, 'Monetary', m)
    
    # Calculate Total Score
    df['Total_Score'] = 100 * df['R_Score'] + 10 * df['F_Score'] + df['M_Score']
    
    return df
