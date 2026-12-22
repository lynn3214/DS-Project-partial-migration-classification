def redkite_surrogate_ids(n):
    if n<0: raise ValueError('n must be nonnegative')
    return [f'RK_ROW_{i:04d}' for i in range(1,n+1)]

def earliest_complete(frame,id_col,year_col,predictors):
    d=frame.loc[frame.eligible.astype(bool)].copy()
    d=d.dropna(subset=[id_col,year_col,'y',*predictors])
    d=d.sort_values([id_col,year_col],kind='stable')
    return d.drop_duplicates(id_col,keep='first').reset_index(drop=True)
